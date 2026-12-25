import csv
import os
import warnings
import posixpath
import zipfile
import xml.etree.ElementTree as ET
import re
import html
import io
from pathlib import Path
from typing import Any, cast, TextIO

import pandas as pd
import xlrd
import xlsxwriter
from odf.table import Table, TableRow, TableCell

from configs import DataConfig, ParserConfig, SaveConfig
from data_to_pandas import DataToPandas

try:
    from pyarrow.lib import ArrowInvalid
    PYARROW_ERRORS = (ArrowInvalid,)
except ImportError:
    PYARROW_ERRORS = ()


# Список значений CSV, которые нужно считать пустыми (NaN)
CUSTOM_NA = ["", " ", "null", "NULL", "None", "nan", "NaN", "-", "N/A", "n/a"]

# region Обзор файла данных Excel и Ods
# =====================================
def get_excel_info(file_path: str, engine: str, search_dimension: bool) -> DataConfig:
    """Получение data_config c обзорной информацией файла Excel, ODS {лист: количество строк и столбцов}."""

    path = Path(file_path)
    file_ext = path.suffix.lower()
    try:
        if not path.exists():
            return DataConfig(review_status=False, message="Файл не найден или недоступен.")
        if os.path.getsize(path) == 0:
            return DataConfig(review_status=False, message="Файл пуст.")
    except Exception as e:
        return DataConfig(review_status=False, message=f"Ошибка доступа к файлу: {e}")

    xl = None
    sheets_dict: dict[str, tuple[Any, Any]] = {}
    vba_macros = False
    try:
        # Режим без определения размерности (только имена листов)
        if not search_dimension:
            if file_ext in (".xlsx", ".xlsm"):
                # Чтение из xl/workbook.xml без запуска pandas и парсинга строк
                sheets_dict, vba_macros = get_xlsx_sheet_names_fast(file_path)
            else:
                xl = pd.ExcelFile(file_path, engine=engine) # type: ignore
                if not xl.sheet_names:
                    return DataConfig(review_status=False, message="В файле нет листов.")
                sheet_names: list[str] = [str(s) for s in xl.sheet_names]
                sheets_dict = {sheet_name: ("не определено", "не определено") for sheet_name in sheet_names}
        # Режим с определением размерности
        else:
            if file_ext in (".xlsx", ".xlsm"):
                # Используем самую быструю функцию чтения Excel как zip-архива (без pandas)
                sheets_dict, vba_macros = get_sheets_dict_for_big_excel(file_path)

            elif file_ext == ".xls" and engine == "xlrd":
                # Т.к. количество строк в .xls ограничено ~65 тыс.,
                # рекомендуется определять размерность (но если листов очень много, то не нужно)
                wb_xls = xlrd.open_workbook(str(path), on_demand=True)
                try:
                    for sheet_name in wb_xls.sheet_names():
                        sheet = wb_xls.sheet_by_name(sheet_name)
                        if sheet.nrows > 0:
                            sheets_dict[str(sheet_name)] = (sheet.nrows, sheet.ncols,)
                finally:
                    wb_xls.release_resources()

            elif file_ext in (".xls", ".xlsb", ".ods"):
                xl = pd.ExcelFile(file_path, engine=engine) # type: ignore
                if not xl.sheet_names:
                    return DataConfig(review_status=False, message="В файле нет листов.")

                sheet_names = [str(s) for s in xl.sheet_names]
                wb: Any = xl.book

                if engine == 'calamine':
                    # Сочетание движка calamine и расширения файла .xlsb / .ods
                    # дает прирост в скорости примерно в 2 раза (12.5 сек против 20 сек на 2.5 млн строк)
                    for sheet_name in sheet_names:
                        # Получаем объект листа метод calamine
                        calamine_sheet = wb.get_sheet_by_name(sheet_name)
                        # В Python-версии calamine данные преобразуются в список списков (матрицу)
                        # используем метод to_python() без загрузки строк в DataFrame
                        # Данный способ самый быстрый, особенно для .xlsb
                        data = calamine_sheet.to_python(skip_empty_area=False)
                        rows_count = len(data)
                        cols_count = len(data[0]) if rows_count > 0 else 0
                        if rows_count > 0:
                            sheets_dict[sheet_name] = (rows_count, cols_count)
                elif engine == "pyxlsb" and file_ext == ".xlsb":
                    for sheet_name in sheet_names:
                        with wb.get_sheet(sheet_name) as ws:
                            max_row = 0
                            max_col = 0
                            for row in ws.rows():
                                if row:
                                    max_row = max(max_row, row.r + 1)
                                    for cell in row:
                                        if cell.v is not None:
                                            max_col = max(max_col, cell.c + 1)
                            if max_row > 0:
                                sheets_dict[sheet_name] = (max_row, max_col)
                elif engine == "odf" and file_ext == ".ods":
                    for sheet in wb.getElementsByType(Table):
                        sheet_name = str(sheet.getAttribute("name"))
                        rows = sheet.getElementsByType(TableRow)
                        real_rows = 0
                        max_cols = 0
                        for row_idx, row in enumerate(rows, start=1):
                            cells = row.getElementsByType(TableCell)
                            current_cols = 0
                            row_has_data = False

                            for cell in cells:
                                repeated = cell.getAttribute("numbercolumnsrepeated")
                                span = int(repeated) if repeated else 1
                                if cell.childNodes or cell.getAttribute("formula"):
                                    row_has_data = True
                                    current_cols += span
                                    if current_cols > max_cols:
                                        max_cols = current_cols
                                else:
                                    current_cols += span
                            if row_has_data:
                                real_rows = row_idx

                        if real_rows > 0:
                            sheets_dict[sheet_name] = (real_rows, max_cols)
    finally:
        if xl is not None:
            xl.close()
    if not sheets_dict:
        return DataConfig(review_status=False, message="Файл пустой.")
    return DataConfig(
        file_type="Excel",
        file_path=file_path,
        review_status=True,
        message="Файл проанализирован успешно.",
        engine=engine,
        vba_macros=vba_macros,
        sheets_dict=sheets_dict,
    )

# endregion

# region Заголовок и др.

# Создание матрицы выделенных ячеек
# =================================
def create_rows_list(model: DataToPandas, rows: list[int]) -> list[list]:
    columns_count = model.columnCount()
    result_list = []
    for r in rows:
        row_data = []
        for c in range(columns_count):
            idx = model.index(r,c)
            val = model.data(idx)
            val = ' '.join(str(val).split())
            row_data.append(val)
        result_list.append(row_data)
    return result_list


# Пропуск шапки в DataFrame
# =========================
def clear_row_skip_df(df: pd.DataFrame, row_skip: int)-> pd.DataFrame:
    # row_skip использовать для пропуска строки с новым заголовком при условии,
    # что на всех этапах данные очищаются функцией clear_df
    if row_skip > 0:
        df = df.iloc[row_skip:]
        df = df.reset_index(drop=True)
    return df


# Проверка на дубли
# =================
def check_unique_string_list(str_list: list[str]) -> bool:
    return len(set(str_list)) == len(str_list)


# Установка нового заголовка на df
# ================================
def set_new_header(df: pd.DataFrame, data_config: DataConfig, sheet_name: str, only_skip: bool = False) -> pd.DataFrame:
    if df is None or data_config is None or not sheet_name:
        raise ValueError(
            f"Некорректные аргументы в set_new_header: "
            f"df is None={df is None}, data_config is None={data_config is None}, sheet_name={sheet_name!r}"
        )

    rows_old_header_list = data_config.rows_old_headers.get(sheet_name)
    new_header_list = data_config.new_headers.get(sheet_name)
    # Определяем сколько пропустить строк сверху
    row_skip = max(rows_old_header_list) + 1 if rows_old_header_list else 0
    if row_skip > 0:
        # Удаляем шапку
        df = clear_row_skip_df(df, row_skip)
    if only_skip:
        return df

    # Получаем список с заголовком
    if new_header_list:
        if len(df.columns) > len(new_header_list):
            difference = len(df.columns) - len(new_header_list)
            count = len(new_header_list)
            for i in range(difference):
                new_header_list.append(f'Колонка {count+i}')
    else:
        # Если заголовка нет создаем заголовок из номеров колонок,
        # предполагая дальнейшую корректировку
        cols_count = df.shape[1]
        new_header_list = [str(i) for i in range(cols_count)]
        data_config.new_headers[sheet_name] = new_header_list
    # Устанавливаем заголовок
    if new_header_list and len(new_header_list) == len(df.columns):
        df.columns = new_header_list
    return df


# Получении информации о листе Excel или файле CSV
# ================================================
def get_info_sheet_text(data_config: DataConfig, sheet_name: str) -> str:
    result = ''
    if data_config is not None and data_config.sheets_dict is not None:
        r, c = data_config.sheets_dict[sheet_name]
        if data_config.file_type == 'Excel':
            result = f'После очистки на листе строк = {r}, колонок = {c}.'
        if data_config.file_type == 'CSV':
            result = f'После очистки количество строк  = {r}, колонок = {c}.'
    return result


# Получении справочной информации о файле из DataConfig
# =====================================================
def get_info_data_config(data_config: DataConfig) -> dict[str, str]:
    result = {}
    if data_config is not None:
        if data_config.file_type == 'Excel':
            result['file_info'] = f'Для чтения использован движок: {data_config.engine}.'
            result['macros'] = 'В файле есть макросы.' if data_config.vba_macros else ''
        if data_config.file_type == 'CSV':
            result['file_info'] = (f'Для чтения использован движок: {data_config.engine}.\n'
                     f'Кодировка: {data_config.csv_encoding}, разделитель: {data_config.csv_separator}')
            result['macros'] = ''
    return result

# endregion

# region Получение данных
# =======================
def get_data(data_config: DataConfig, count_rows: int | None, set_header: bool = False) -> dict:
    """Получение данных из файла (Excel, Ods, CSV) с учетом нового загловка."""

    file_path = data_config.file_path
    engine = data_config.engine
    file_name = data_config.file_name
    if data_config.file_type == 'Excel':
        sheets_list = list(data_config.sheets_dict.keys())
        dtype = data_config.dtype
    if data_config.file_type == 'CSV':
        sep=data_config.csv_separator
        encoding=data_config.csv_encoding
        columns_list = data_config.columns.get(data_config.file_name)
        names=columns_list if columns_list else None

    result_sheets_dict: dict[str, pd.DataFrame] = {}
    usecols: list[int] | None = None
    min_cols_sheet_name: str | None = None
    # Список для битых строк или ошибок
    bad_lines_list = []

    # Если в предпросмотре стоит галочка Одинаковая структура у всех листов или Объединять листы
    if ( (data_config.same_structure or data_config.concat)
        and data_config.columns_load and len(data_config.columns_load) == 1 ):
        min_cols_sheet_name, usecols = next(iter(data_config.columns_load.items()))

    only_skip = data_config.concat and not data_config.same_structure

    # ЧИТАЕМ EXCEL
    if data_config.file_type == 'Excel':
        try:
            excel_sheets = pd.read_excel(file_path, sheet_name=sheets_list, nrows=count_rows,
                                         engine=engine, header=None, usecols=usecols, dtype=dtype) # type: ignore
        except Exception as e:
            msg = f'Exception: При чтении файла Excel движком {engine} произошла ошибка: {e}.'
            bad_lines_list.append(msg)

        # ФОРМИРУЕМ ИТОГОВЫЙ СЛОВАРЬ
        for sheet_name, df in excel_sheets.items():
            df = clear_df(df)
            if df.empty:
                # Если на листе нет данных, то удаляем из словаря
                data_config.sheets_dict.pop(sheet_name, None)
                continue

            # Создаем словарь слов из шапки
            rows_header = data_config.rows_old_headers.get(sheet_name) if data_config.rows_old_headers else None
            if rows_header:
                r = rows_header[-1]
                df_headers = df[:r+1]
                words = {cell.lower() for row in df_headers.itertuples(index=False, name=None) for cell in row if cell}
                data_config.headers_words[sheet_name] = words

            # Если в предпросмотре были удалены колонки
            if not data_config.same_structure and data_config.columns_load and data_config.columns_load.get(sheet_name):
                cols = cast(list, data_config.columns_load[sheet_name])
                df = df.loc[:, cols]
            if set_header:
                df = set_new_header(df, data_config, sheet_name, only_skip)
            if count_rows is None and not data_config.concat:
                # Определяем точную размерность df (при загрузке всех данных)
                data_config.sheets_dict[sheet_name] = (df.shape[0], df.shape[1])
            # Результат в виде словаря имя листа: DataFame
            result_sheets_dict[sheet_name] = df

        if data_config.concat:
            df = [ df.set_axis(range(df.shape[1]), axis=1)
                   for df in result_sheets_dict.values() ]
            result_sheets_dict.clear()
            df = pd.concat(df, ignore_index=True)
            # Переопределяем словари
            data_config.old_sheets_dict = data_config.copy_sheets_list()
            rows_old_header = []
            new_header = []
            header_words = set()
            if min_cols_sheet_name:
                new_header = data_config.new_headers.get(min_cols_sheet_name)
            else:
                # Берем заголовок по первому в списке листу
                if data_config.new_headers:
                    new_header = next(iter(data_config.new_headers.values()))
            if data_config.headers_words:
                header_words = {word for s in data_config.headers_words.values() if s for word in s}

            data_config.sheets_dict.clear()
            data_config.rows_old_headers.clear()
            data_config.new_headers.clear()
            data_config.headers_words.clear()
            data_config.sheets_dict[file_name] = (df.shape[0], df.shape[1])
            data_config.rows_old_headers[file_name] = rows_old_header
            data_config.new_headers[file_name] = new_header
            data_config.headers_words[file_name] = header_words
            if set_header:
                df = set_new_header(df, data_config, file_name, only_skip=False)
            result_sheets_dict[file_name] = df

        return {'bad_lines_list': bad_lines_list, 'data': result_sheets_dict, 'data_config': data_config}
    else:
    # ЧИТАЕМ CSV
        df = None
        # Обработчик битых строк
        def handle_bad_lines(bad_line: list) -> None:
            bad_lines_list.append(bad_line)
            return None

        if engine == 'pyarrow' and count_rows is None:
            try:
                df = pd.read_csv(file_path, sep=sep, encoding=encoding, header=None, nrows=None, engine=engine,
                                na_values=CUSTOM_NA, keep_default_na=True, usecols=usecols)
            except (ValueError, ImportError, pd.errors.ParserError, *PYARROW_ERRORS) as e:
                msg = (f'Exception: При чтении файла CSV движком pyarrow произошла ошибка:\n{e}.\n'
                      f'Выполнена попытка чтения движком python.')
                bad_lines_list.append(msg)
                engine = 'python'
                data_config.engine = engine

        if df is None and engine != 'python':
            engine = 'c'
            try:
                with warnings.catch_warnings(record=True) as caught_warnings:
                    warnings.simplefilter("always")
                    df = pd.read_csv(
                        file_path,
                        sep=sep,
                        encoding=encoding,
                        header=None,
                        nrows=count_rows,
                        engine='c',
                        on_bad_lines='warn',
                        skip_blank_lines=True,
                        skipinitialspace=True,
                        na_values=CUSTOM_NA,
                        keep_default_na=True,
                        names=names,
                    )

                for w in caught_warnings:
                    msg = str(w.message)
                    if 'Skipping line' in msg:
                        bad_lines_list.append(msg)

            except Exception as e:
                # При ошибке кавычек или парсинга в 'c' — переключаемся на безопасный 'python'
                msg = (
                    f'Exception: При чтении файла CSV движком c произошла ошибка:\n{e}.\n'
                    f'Выполнена попытка чтения движком python.'
                )
                bad_lines_list.append(msg)
                engine = 'python'
                data_config.engine = engine
                df = None

        # Читаем движком 'python' через защищённый поток _CleanQuotesStream
        if df is None and engine == 'python':
            try:
                with open(file_path, encoding=encoding, errors='replace') as f:
                    stream = cast(TextIO, _CleanQuotesStream(f, sep, bad_lines_list))
                    df = pd.read_csv(
                        stream,
                        sep=sep,
                        header=None,
                        nrows=count_rows,
                        engine='python',
                        on_bad_lines=handle_bad_lines,
                        skip_blank_lines=True,
                        skipinitialspace=True,
                        na_values=CUSTOM_NA,
                        keep_default_na=True,
                        names=names,
                    )
            except Exception as e:
                msg = f'Exception: При чтении файла CSV движком python произошла ошибка: {e}.'
                bad_lines_list.append(msg)

        if usecols is not None and df is not None:
            df = df[list(usecols)]

        if df is not None:
            df = clear_df(df)

        if df is None or df.empty:
            return {'bad_lines_list': bad_lines_list, 'data': {}, 'data_config': data_config}

        # Определяем точную размерность df (при загрузке всех данных)
        if count_rows is None:
            data_config.sheets_dict[file_name] = (df.shape[0], df.shape[1])
        if set_header:
           df = set_new_header(df, data_config, file_name)
        # Результат в виде словаря из одного айтема
        result_sheets_dict[file_name] = df

        return {'bad_lines_list': bad_lines_list, 'data': result_sheets_dict, 'data_config': data_config}


# region Разбор bad_lines_list
# ============================
def parse_bad_lines_list(bad_lines_list: list[list[Any]]) -> dict:
    """Разбор bad_lines_list на сообщения об ошибках и битые строки CSV."""

    messages: list[str] = []
    # Список битых строк CSV
    bad_lines: list[list[str]] = []
    EX_PREFIX = 'Exception: '
    SKIP_PREFIX = 'Skipping line'
    msg: str = ''
    # Сортируем ошибки и битые строки CSV
    for item in bad_lines_list:
        if isinstance(item, list):
            if item:
                bad_lines.append(item)
            continue
        m = str(item).strip()
        if m.startswith(EX_PREFIX):
            messages.append(m.removeprefix(EX_PREFIX).strip())
        elif m.startswith(SKIP_PREFIX):
            m = (f'Возникла ошибка в строке {m.removeprefix(SKIP_PREFIX).strip()}.'
                    f'Рекомендуется загрузить файл CSV движком «python».\n')
            messages.append(m)
    msg = '\n'.join(messages) if messages else ''

    return {'msg': msg, 'bad_lines': bad_lines}


# region Сохранение в файл
# ========================
def save_data(sheets_dict: dict, save_config: SaveConfig) -> dict [str, Any]:
    file_path = save_config.file_path
    engine = save_config.engine

    result = {}
    result['file_path'] = file_path
    try:
        ext = Path(file_path).suffix.lower()
        if ext in (".xlsx", ".ods"):
            if engine == "xlsxwriter":
                save_to_excel_xlsxwriter(sheets_dict, save_config)
            if engine in ("openpyxl", "odf"):
                with pd.ExcelWriter(file_path, engine=engine) as writer:
                    for sheet_name, df in sheets_dict.items():
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
        elif ext == ".csv":
            _, df = next(iter(sheets_dict.items()))
            if df is not None:
                df.to_csv(file_path, index=False, encoding="utf-8-sig", sep=";")
        result['result_save'] = True
        result['error'] = None
        return result
    except Exception as e:
        result['result_save'] = False
        result['error'] = e
        return result

# endregion

# region Фильтрация
# =================

def create_mask(df_source: pd.DataFrame, words: set[str]) -> pd.Series:
    mask_list = []
    for row in df_source.itertuples(index=False, name=None):
        cells = [(cell).lower() for cell in row if cell != '']
        if not cells:
            mask_list.append(False)
            continue
        matches = sum(1 for cell in cells if cell in words)
        is_duplicate = (matches == len(cells)) or (matches>=2)
        mask_list.append(is_duplicate)
    return pd.Series(mask_list, index = df_source.index, dtype=bool)

# endregion

# region ИИ Google
# ================

class _CleanQuotesStream(io.TextIOBase):
    """Потоковый файлоподобный объект с методами .read() и .readline() для pd.read_csv,
    отсеивающий строки с непарными явными кавычками в bad_lines_list."""

    def __init__(self, file_obj, sep: str, bad_lines: list):
        self._file = file_obj
        self._sep = sep
        self._bad_lines = bad_lines
        self._buffer = ""

    def readable(self) -> bool:
        return True

    def readline(self, size: int = -1) -> str:
        if self._buffer:
            idx = self._buffer.find('\n')
            if idx != -1:
                line, self._buffer = self._buffer[:idx + 1], self._buffer[idx + 1:]
                return line
            line, self._buffer = self._buffer, ""
            return line

        while True:
            line = self._file.readline(size)
            if not line:
                return ""
            # Считаем только неэкранированные кавычки (игнорируем \")
            unescaped_quotes = line.count('"')
            if line.strip() and unescaped_quotes % 2 != 0:
                self._bad_lines.append(line.rstrip('\r\n').split(self._sep))
                continue
            return line

    def read(self, size: int | None = -1) -> str:
        while size is None or size < 0 or len(self._buffer) < size:
            line = self.readline()
            if not line:
                break
            self._buffer += line

        if size is None or size < 0:
            res, self._buffer = self._buffer, ""
            return res

        res, self._buffer = self._buffer[:size], self._buffer[size:]
        return res


# Обзор файла данных CSV
# ======================
def get_csv_info(path: str, parser_config: ParserConfig) -> DataConfig:
    """Получение data_config c обзорной информацией файла CSV кодировка, разделитель, количество строк и столбцов (ИИ Google)."""

    # Получаем точный размер файла на диске
    try:
        file_size_bytes = os.path.getsize(path)
    except FileNotFoundError:
        return DataConfig(review_status=False, message="Файл не найден или недоступен.")

    if file_size_bytes == 0:
        return DataConfig(review_status=False, message="Файл пуст.")
    # Определяем кодировку
    encoding = "utf-8"
    try:
        with open(path, encoding="utf-8") as f:
            f.read(2048)
    except UnicodeDecodeError:
        encoding = "windows-1251"
    # Анализируем кусочек файла (разделитель и заголовки)
    with open(path, encoding=encoding, errors="ignore") as f:
        sample = f.read(4096)
        if not sample:
            return DataConfig(review_status=False, message="Файл пуст.")

        sniffer = csv.Sniffer()
        try:
            dialect = sniffer.sniff(sample, delimiters=",;\t")
            # Проверяем, есть ли заголовки (True/False)
            has_header = sniffer.has_header(sample)
        except csv.Error:
            dialect = csv.excel
            dialect.delimiter = ";"
            has_header = False  # Если структура сложная, безопаснее считать, что заголовков нет
        separator = dialect.delimiter
    # Подсчет строк по количеству переновос строки \n
    count_lines = 0
    with open(path, 'rb') as f:
        while chunk := f.read(1024 * 1024):
            count_lines = count_lines + chunk.count(b'\n')
    # Подсчет колонок для первой строки с данными, разделенными separator
    comment_char = '#'
    with open(path, encoding=encoding, newline='') as f:
        line_number = 0
        first_valid_row = None
        for line in f:
            line_number += 1
            cleaned = line.strip()
            # Пропускаем пустые строки и строки-комментарии
            if not cleaned or cleaned.startswith(comment_char):
                continue
            # На всякий случай проверяем, есть ли в строке разделитель
            # (чтобы отсечь текстовые заголовки без данных)
            if separator in cleaned:
                # Парсим строку через csv.reader
                first_valid_row = next(csv.reader([cleaned], delimiter=separator))
                break
    if first_valid_row:
        count_cols = len(first_valid_row)

    sheets_dict={}
    csv_name = os.path.basename(path)
    sheets_dict[csv_name] = (count_lines, count_cols)
    return DataConfig(
            file_type = 'CSV',
            file_path = path,
            review_status = True,
            message = "Обзор файла выполнен успешно.",
            engine = parser_config.csv_engine,
            csv_encoding = encoding,
            csv_separator = separator,
            csv_has_header = has_header,
            sheets_dict=sheets_dict
             )

# Комплекс функций для получение размерности для большого файла Excel .xlsx и .xlsm
# ==================================================================================
def _col_letters_to_num(letters: str) -> int:
    """Переводит буквенное обозначение колонки Excel (A, B, ..., AA) в число (1, 2, ..., 27)."""

    num = 0
    for char in letters:
        num = num * 26 + (ord(char) - 64)
    return num


def _detect_max_cols(first_chunk: bytes) -> int:
    """Определяет точное количество колонок по тегу <dimension> или по первым 30 строкам."""

    # 1. Ищем правую границу в <dimension ref="A1:Z5000"/> или одиночном <dimension ref="A1"/>
    dim_match = re.search(rb'<(?:\w+:)?dimension\s+ref="(?:[A-Z]+\d+:)?([A-Z]+)\d+"', first_chunk)
    if dim_match:
        return _col_letters_to_num(dim_match.group(1).decode('ascii'))
    # 2. Если dimension отсутствует (например, в выгрузках 1С), сканируем первые 30 строк
    rows = re.findall(rb'<(?:\w+:)?row\b[^>]*>.*?</(?:\w+:)?row>', first_chunk, flags=re.DOTALL)[:30]
    max_col = 0
    for row in rows:
        cell_refs = re.findall(rb'\br="([A-Z]+)\d+"', row)
        if cell_refs:
            last_col_letters = cell_refs[-1].decode('ascii')
            max_col = max(max_col, _col_letters_to_num(last_col_letters))
        else:
            # Фолбэк для файлов, где генератор опустил атрибут координат r="A1" у ячеек <c>
            cells_count = len(re.findall(rb'<(?:\w+:)?c\b', row))
            max_col = max(max_col, cells_count)
    return max_col


def get_sheets_dict_for_big_excel(file_path: str, skip_hidden: bool = False,) -> tuple[dict[str, tuple[Any, Any]], bool]:
    """Быстро сканирует структуру .xlsx / .xlsm файла.

    Возвращает кортеж:
    - Словарь {имя_листа: (количество_строк, количество_колонок)}
    - Флаг наличия макросов VBA (True / False)
    """
    sheets_info: dict[str, tuple[int | Any, int | Any]] = {}

    with zipfile.ZipFile(file_path, 'r') as z:
        archive_files = {name.lower(): name for name in z.namelist()}
        # 1. Проверяем наличие макросов
        has_macros = any(name.endswith('vbaproject.bin') for name in archive_files)
        # 2. Читаем связи через регулярку (без падения на битом XML)
        rels_real_name = archive_files.get('xl/_rels/workbook.xml.rels')
        if not rels_real_name:
            return sheets_info, has_macros
        rels_text = z.read(rels_real_name).decode('utf-8', errors='replace')
        rid_to_target: dict[str, str] = {}
        for rel_tag in re.findall(r'<(?:\w+:)?Relationship\b[^>]+>', rels_text):
            id_m = re.search(r'\bId=["\']([^"\']+)["\']', rel_tag, flags=re.IGNORECASE)
            target_m = re.search(r'\bTarget=["\']([^"\']+)["\']', rel_tag, flags=re.IGNORECASE)
            if id_m and target_m:
                rid = id_m.group(1)
                target = target_m.group(1).replace('\\', '/')
                clean_target = (
                    target.lstrip('/')
                    if target.startswith('/')
                    else posixpath.normpath(posixpath.join('xl', target))
                )
                rid_to_target[rid] = clean_target.lower()
        # 3. Читаем блок <sheets> через регулярку (игнорируем мусор в <definedNames> ниже)
        wb_real_name = archive_files.get('xl/workbook.xml')
        if not wb_real_name:
            return sheets_info, has_macros
        wb_text = z.read(wb_real_name).decode('utf-8', errors='replace')
        sheets_block = re.search(r'<(?:\w+:)?sheets\b[^>]*>(.*?)</(?:\w+:)?sheets>', wb_text, flags=re.DOTALL)
        sheets: list[tuple[str, str]] = []
        if sheets_block:
            for sheet_tag in re.findall(r'<(?:\w+:)?sheet\b[^>]+>', sheets_block.group(1)):
                state_m = re.search(r'\bstate=["\']([^"\']+)["\']', sheet_tag)
                state = state_m.group(1) if state_m else 'visible'
                if skip_hidden and state in ('hidden', 'veryHidden'):
                    continue
                name_m = re.search(r'\bname=["\']([^"\']+)["\']', sheet_tag)
                rid_m = re.search(r'\b(?:[\w-]+:)?id=["\']([^"\']+)["\']', sheet_tag)
                if name_m and rid_m:
                    # Декодируем HTML-сущности (&amp;, &quot; и др.) в названиях листов
                    name = html.unescape(name_m.group(1))
                    rid = rid_m.group(1)
                    target_lower = rid_to_target.get(rid)
                    if target_lower and target_lower in archive_files:
                        sheets.append((name, archive_files[target_lower]))
        # 4. Потоковый подсчет строк и колонок
        for name, target_file in sheets:
            row_count = 0
            col_count = 0
            header_buf = b''
            cols_detected = False
            with z.open(target_file) as f:
                while chunk := f.read(1024 * 1024):
                    row_count += (
                        chunk.count(b'<row ') + chunk.count(b'<row>') +
                        chunk.count(b':row ') + chunk.count(b':row>')
                    )
                    if not cols_detected:
                        header_buf += chunk
                        if len(header_buf) >= 65536:
                            col_count = _detect_max_cols(header_buf[:131072])
                            cols_detected = True
                            header_buf = b''
            if not cols_detected and header_buf:
                col_count = _detect_max_cols(header_buf)
            sheets_info[name] = (row_count, col_count)
    # Если файл нестандартный, возвращаем список листов без размерности
    if not sheets_info:
        return get_xlsx_sheet_names_fast(file_path)
    return sheets_info, has_macros


# Получение имен листов для большого файла Excel .xlsx и .xlsm
# =============================================================
def get_xlsx_sheet_names_fast(file_path: str) -> tuple[dict[str, tuple[str, str]], bool]:
    """Получение имен листов для большого файла Excel .xlsx и .xlsm без определения размерности."""

    sheets_dict: dict[str, tuple[str, str]] = {}
    vba_macros = False
    try:
        with zipfile.ZipFile(file_path, "r") as zf:
            vba_macros = any(name.lower() == "xl/vbaproject.bin" for name in zf.namelist())
            with zf.open("xl/workbook.xml") as f:
                tree = ET.parse(f)
                root = tree.getroot()
                for elem in root.iter():
                    if elem.tag == "sheet" or elem.tag.endswith("}sheet"):
                        name = elem.attrib.get("name")
                        if name:
                            sheets_dict[name] = ("не определено", "не определено")
    except (zipfile.BadZipFile, KeyError, ET.ParseError):
        pass
    # Если архив битый
    if not sheets_dict:
        with pd.ExcelFile(file_path) as xl:
            sheets_dict = {str(sheet): ("не определено", "не определено") for sheet in xl.sheet_names}
    return sheets_dict, vba_macros


# Сохранение файла Excel с форматированием движком xlsxwriter
# ===========================================================
def to_excel_value(val):
    if pd.isna(val):
        return None
    if isinstance(val, pd.Timestamp):
        return val.to_pydatetime()
    return val


def save_to_excel_xlsxwriter(sheets_dict: dict [str, pd.DataFrame], save_config: SaveConfig):
    file_path = save_config.file_path
    convert_string_dates: bool = save_config.convert_string_dates

    options = {
        "strings_to_formulas": False,
        "constant_memory": True,
    }
    workbook = xlsxwriter.Workbook(file_path, options)
    # Создаем стили ОДИН раз для всей книги
    header_format = workbook.add_format({
        "bold": True,
        "text_wrap": True,
        "valign": "vcenter",
        "align": "center",
        "fg_color": "#CEE9C4",
        "border": 1,
    })
    cell_border_format = workbook.add_format({
        "border": 1,
        "valign": "vcenter",
    })
    date_format = workbook.add_format({
        "border": 1,
        "valign": "vcenter",
        "num_format": "dd.mm.yyyy",  # Или "dd.mm.yyyy hh:mm", если нужно время
    })
    try:
        for sheet_name, raw_df in sheets_dict.items():
            # Превращаем строковые даты в настоящие datetime64
            df = convert_string_to_dates(raw_df) if convert_string_dates else raw_df
            safe_name = str(sheet_name)[:31]
            worksheet = workbook.add_worksheet(safe_name)
            # Записываем шапку (строка 0)
            worksheet.set_row(0, 28)
            worksheet.write_row(0, 0, [str(col) for col in df.columns], header_format)
            # Теперь is_date_col поймает и исходные datetime64, и бывшие строки!
            is_date_col = [pd.api.types.is_datetime64_any_dtype(df[col]) for col in df.columns]
            # Считаем ширину и задаем формат дат для колонок ДО записи строк
            sample_df = df.head(100)
            for col_num, col_name in enumerate(df.columns):
                if is_date_col[col_num]:
                    # Для дат фиксируем удобную ширину (12 для даты, 18 если со временем)
                    col_width = 12
                    # Передаем date_format для всей колонки, чтобы Excel понимал, что это дата
                    worksheet.set_column(col_num, col_num, col_width, date_format)
                else:
                    col_max = sample_df[col_name].astype(str).str.len().max() if not sample_df.empty else 0
                    max_len = max(col_max, len(str(col_name)))
                    col_width = min(max(max_len + 3, 10), 45)
                    worksheet.set_column(col_num, col_num, col_width)
            # Подготавливаем данные и записываем построчно
            # Если в колонках с датами есть часовые пояса (tz-aware), убираем их, иначе xlsxwriter выдаст ошибку
            df_to_write = df.copy()
            for col_num, col_name in enumerate(df_to_write.columns):
                if is_date_col[col_num] and getattr(df_to_write[col_name].dt, "tz", None) is not None:
                    df_to_write[col_name] = df_to_write[col_name].dt.tz_localize(None)
            has_dates = any(is_date_col)
            for row_idx, row in enumerate(df_to_write.itertuples(index=False, name=None), start=1):
                # Заменяем NaN/NaT на None
                clean_row = [to_excel_value(val) for val in row]
                if has_dates:
                    for col_num, val in enumerate(clean_row):
                        fmt = date_format if is_date_col[col_num] else cell_border_format
                        worksheet.write(row_idx, col_num, val, fmt)
                else:
                    worksheet.write_row(row_idx, 0, clean_row, cell_border_format)
            # Настройки печати под А4
            worksheet.set_paper(9)
            worksheet.set_landscape()
            worksheet.fit_to_pages(1, 0)
            worksheet.repeat_rows(0)
            worksheet.freeze_panes(1, 0)
            worksheet.hide_gridlines(0)
            worksheet.print_gridlines = True
    finally:
        workbook.close()


# Конвертируем строки в даты datetime64
# =====================================
def convert_string_to_dates(df: pd.DataFrame) -> pd.DataFrame:
    df_res = df.copy()
    # Идем по числовым индексам столбцов — это защищает от дубликатов имен колонок
    for col_idx in range(df_res.shape[1]):
        series = df_res.iloc[:, col_idx]
        # Проверяем только строковые/объектные колонки
        if not (pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series)):
            continue
        # Берем первые 50 непустых значений
        sample = series.dropna().head(50)
        if sample.empty:
            continue
        # Проверяем через обычный Python, что элементы — это действительно строки,
        # а не списки, словари или числа, и их длина похожа на дату (от 8 до 26 символов)
        valid_strings = []
        for val in sample:
            if not isinstance(val, str):
                valid_strings = []
                break
            s = val.strip()
            # Ссылки (http://...) и длинные тексты сразу отсеются здесь
            if not (8 <= len(s) <= 26) or "://" in s or "www." in s:
                valid_strings = []
                break
            valid_strings.append(s)
        if not valid_strings:
            continue
        # Пробуем распарсить очищенную выборку строк
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            parsed_sample = pd.to_datetime(pd.Series(valid_strings), dayfirst=True, errors="coerce")
        # Если >= 90% значений распознались как даты — конвертируем весь столбец
        if parsed_sample.notna().mean() >= 0.9:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                df_res.iloc[:, col_idx] = pd.to_datetime(series, dayfirst=True, errors="coerce")
    return df_res


# Очистка DataFrame
# =================
def clear_df(df: pd.DataFrame, drop_empty_cols: bool = True) -> pd.DataFrame:
    for col in df.columns:
        if not pd.api.types.is_numeric_dtype(df[col].dtype):
            s = df[col].astype(str).where(df[col].notna(), "")
            s = s.str.strip().str.replace(r"\s+", " ", regex=True)
            df[col] = s.mask(s == "", pd.NA)

    df = df.dropna(how="all", axis=0)
    if drop_empty_cols and not df.empty:
        df = df.dropna(how="all", axis=1)

    for col in df.columns:
        if not pd.api.types.is_numeric_dtype(df[col].dtype):
            df[col] = df[col].fillna("")
    # Перегружаем только индексы строк (колонки НЕ ТРОГАТЬ!)
    return df.reset_index(drop=True)


# Очищаем csv
# ==================
def cleaning_html_text(text: str, data_config: DataConfig) -> dict:
    """Очищаем csv текст, содержащий html сущности (для редактора битых строк)."""

    if not isinstance(text, str) or not text.strip():
        return {'data': None, 'bad_lines_list': []}
    sep = data_config.csv_separator
    file_name = data_config.file_name

    # Получаем список колонок в изначальном виде
    columns_list = data_config.columns.get(data_config.file_name)
    # Получаем список колонок при загрузке
    usecols = None
    if data_config.columns_load:
        # Если пользователь в окне предпросмотра удалял колонки
        _, usecols = next(iter(data_config.columns_load.items()))

    # Убираем HTML-сущности
    previous_text = None
    while text != previous_text:
        previous_text = text
        text = html.unescape(text)
    #Заменяем неразрывные пробелы (появляются после &nbsp;) на обычные
    text = text.replace('\xa0', ' ')
    # Удаляем HTML-теги
    text = re.sub(r'<[^>]+>', ' ', text)
    # Убираем лишние пробелы и табы, но сохраняем переносы строк (\n)
    text = re.sub(r'[ \t]+', ' ', text)
    # Убираем пустые строки, если они появились после удаления тегов
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    new_header_list = data_config.new_headers.get(file_name)

    expected_cols = len(columns_list) if columns_list else None

    valid_rows: list[list[str]] = []
    bad_lines_list: list[list[str]] = []

    for line in lines:
        # 1. Если в строке нечётное число кавычек — кавычки в ней битые!
        # Не даём csv.reader склеивать колонки, сразу разбиваем по разделителю в bad_lines_list
        if line.count('"') % 2 != 0:
            row = line.split(sep)
            # Убираем пустые хвосты справа, если нужно
            if expected_cols is not None and len(row) > expected_cols:
                while len(row) > expected_cols and not row[-1].strip():
                    row.pop()
            bad_lines_list.append(row)
            continue
        # 2. Если кавычки парные — парсим штатно через csv.reader
        try:
            row = next(
                csv.reader(
                    [line],
                    delimiter=sep,
                    quotechar='"',
                    doublequote=True,
                    #escapechar="\\",  # предполагаем, что кавычки экранируются только удвоением ""
                    quoting=csv.QUOTE_MINIMAL,
                )
            )
        except csv.Error:
            bad_lines_list.append(line.split(sep))
            continue
        # Убираем пустые хвосты справа, если колонок больше ожидаемого
        if expected_cols is not None and len(row) > expected_cols:
            while len(row) > expected_cols and not row[-1].strip():
                row.pop()
        # Если после обрезки пустых хвостов колонок всё ещё больше нужного — строка битая
        if expected_cols is not None and len(row) > expected_cols:
            bad_lines_list.append(row)
            continue

        valid_rows.append(row)

    df = pd.DataFrame(valid_rows)
    if not df.empty:
        # Заменяем CUSTOM_NA на pd.NA перед clear_df
        df = df.replace(list(CUSTOM_NA), pd.NA)
        if usecols is not None:
            df = df[list(usecols)]
        df = clear_df(df, drop_empty_cols=False)
        if new_header_list:
            df.columns = new_header_list
    return {'data': df, 'bad_lines_list': bad_lines_list}

# endregion
