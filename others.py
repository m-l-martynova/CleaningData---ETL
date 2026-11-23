# ruff: noqa
# type: ignore
# Старые (измененные) функции
import xlrd
import csv
import openpyxl
from pathlib import Path
import os
import pandas as pd
from typing import Any, cast
import gc
import time
from python_calamine import CalamineWorkbook
from PySide6 import QTabWidget, QTableView, QApplication, QPlainTextEdit, QMessageBox
from PySide6.QtCore import QModelIndex, Qt
from data_to_pandas import DataToPandas
from dataclasses import dataclass, field, asdict
from util_data import set_new_header, DataConfig, clear_df, get_info_sheet_text
from util_qt import set_model_to_table
import zipfile

######################################
# Класс для структуры словаря        #
# с обзорной информацией о CSV файле #
######################################
@dataclass
class CsvConfig:
    review_status: bool = False
    message: str = ''
    rows: int = 0
    cols: int = 0
    encoding: str = "utf-8"
    separator: str = ";"
    has_header: bool = False
    # Количество строк для предпросмотра
    count_rows_preview: int | None = 30
    # Количество строк для загрузки после предпросмотра
    count_rows: int | None = None
    # Строки выделенные пользователем как изначальный заголовок
    # csv: [список строк]
    rows_old_header: dict = field(default_factory=dict)
    # Новый заголовок
    # csv: [список имен колонок]
    new_header: dict = field(default_factory=dict)

########################################
# Класс для структуры словаря          #
# с обзорной информацией о Excel файле #
########################################
@dataclass
class ExcelConfig:
    review_status: bool = False
    message: str = ''
    search_dimension: bool = False
    engine: str = ""
    # Количество строк для предпросмотра
    count_rows_preview: int | None = 30
    # Количество строк для загрузки после предпросмотра
    count_rows: int | None = None
    # Информация о листах (словарь) имя листа: (количество строк, количество столбцов)
    # ИЛИ (если размерность не определяли) имя листа: ('не определено', 'не определено')
    # текущие листы (все или выделенные для предпросмотра)
    sheets_dict: dict = field(default_factory=dict)
    # все
    all_sheets_dict: dict = field(default_factory=dict)
    # Строки выделенные пользователем как изначальный заголовок
    # имя листа: [список строк]
    rows_old_header: dict = field(default_factory=dict)
    # Новый заголовок
    # имя_листа: [список имен колонок]
    new_header: dict = field(default_factory=dict)

    # Возвращает копию словаря с информацией о листах
    # (написано для получения all_sheets_dict)
    def copy_sheets_list(self):
        return {sheets_name: (c, r) for sheets_name, (c, r) in self.sheets_dict.items()}



########################################
# Обзор файла данных Excel             #
# (листы, количество строк и столбцов) #
########################################
def _get_excel_info(file_path: str) -> dict:
    path = Path(file_path)
    ext = path.suffix.lower()
    # Проверяем базовые ошибки (существование и пустоту)
    try:
        if not path.exists():
            return {"status": "failure", "message": "Файл не найден."}
        if os.path.getsize(path) == 0:
            return {"status": "failure", "message": "Файл пуст."}
    except Exception as e:
        return {"status": "failure", "message": f"Ошибка доступа к файлу: {e}"}

    result_sheets = {} # Имена листов будут во вложенном словаре
    try:
        # Обработка формата .xlsx
        if ext == ".xlsx":
            wb = openpyxl.load_workbook(path, read_only=True)
            result_sheets = {
                sheet: (wb[sheet].max_row or 0, wb[sheet].max_column or 0)
                for sheet in wb.sheetnames
            }
            wb.close()
        # Обработка формата .xls
        elif ext == ".xls":
            wb = xlrd.open_workbook(str(path), on_demand=True)
            for sheet_name in wb.sheet_names():
                sheet = wb.sheet_by_name(sheet_name)
                result_sheets[sheet_name] = (sheet.nrows, sheet.ncols)
        else:
            return {"status": "failure", "message": f"Формат {ext} не поддерживается"}
    except Exception as e:
        # Ловим битые файлы, неверные форматы (например, переименованный zip) или пароли
        return {"status": "failure", "message": f"Не удалось прочитать Excel-файл: {e}"}
    return {
        "status": "success",
        "sheets": result_sheets
    }

# С движком calamine
def _get_excel_info_calamine(file_path: str, engine: str) -> dict | None:
    path = Path(file_path)
    try:
        if not path.exists():
            return {"status": "failure", "message": "Файл не найден."}
        if os.path.getsize(path) == 0:
            return {"status": "failure", "message": "Файл пуст."}
    except Exception as e:
        return {"status": "failure", "message": f"Ошибка доступа к файлу: {e}"}

    sheets_dict = {}
    if engine == 'calamine':
        # Делала тесты по времени на файле xlsx из 3 листов: 1млн строк, 1млн, 0.5 млн
        # для разных спосбов (см. ниже)
        # Самые быстрый 12,3 сек  calamine и data = calamine_sheet.to_python(skip_empty_area=False)
        # примерно по 20 сек: стандартный openpyxl
        #                     calamine  и df = xl.parse(sheet_name)
        #                     calamin и wb = CalamineWorkbook.from_path(path),
        #                               затем в цикле r = wb.get_sheet_by_name(name).height c = wb.get_sheet_by_name(name).width
        # Если пересохранить этот файл в xlsb, то время загрузки сокращается в 2 раза до 6 сек
        xl = pd.ExcelFile(file_path, engine='calamine')
        wb: Any = xl.book
        for sheet in xl.sheet_names:
            # Получаем объект листа метод calamine
            calamine_sheet = wb.get_sheet_by_name(sheet)
            # В Python-версии calamine данные преобразуются в список списков (матрицу)
            # используем метод to_python() без загрузки строк в DataFrame
            data = calamine_sheet.to_python(skip_empty_area=False)
            rows_count = len(data)
            cols_count = len(data[0]) if rows_count > 0 else 0
            sheets_dict[sheet] = (rows_count, cols_count)
        xl.close()

    if engine == "openpyxl":
        xl = pd.ExcelFile(file_path, engine="openpyxl")
    if engine == "pyxlsb":
        xl = pd.ExcelFile(file_path, engine="pyxlsb")
    return sheets_dict

# Путь к вашему тестовому Excel-файлу
#FILE_PATH = r'd:\MyPython\data_cleaning\source\plentycar-3.xlsx'
def _get_excel_info(file_path: str, engine: str) -> dict | None:
    path = Path(file_path)

    sheets_dict = {}
    if engine == 'calamine':
        start_time = time.perf_counter()
        wb = CalamineWorkbook.from_path(path)
        end_time = time.perf_counter()
        execution_time = end_time - start_time

        sheets_dict = {}

        #xl = pd.read_excel(file_path, engine='calamine')
        #for name, df in xl.items():
            #sheets_dict[name] = df.shape

        xl = pd.ExcelFile(file_path, engine='calamine')
        #for sheet_name in xl.sheet_names:
            # Парсим лист — это не полная загрузка, а только метаинформация
            #df = xl.parse(sheet_name)
            #sheets_dict[sheet_name] = df.shape

        #for name in wb.sheet_names:
         #   r = wb.get_sheet_by_name(name).height
          #  c = wb.get_sheet_by_name(name).width
           # sheets_dict[name] = (r, c)

    if engine == "openpyxl":
        xl = pd.ExcelFile(file_path, engine="openpyxl")
        wb: Any = xl.book
        for sheet in xl.sheet_names:
            ws = wb[sheet]
            rows_count = ws.max_row
            cols_count = ws.max_column if rows_count > 0 else 0
            sheets_dict[sheet] = (rows_count, cols_count)
        xl.close()
    if engine == "xlrd":
        wb = xlrd.open_workbook(str(path), on_demand=True)
        for sheet_name in wb.sheet_names():
            sheet = wb.sheet_by_name(sheet_name)
            sheets_dict[sheet_name] = (sheet.nrows, sheet.ncols)
    if engine == "pyxlsb":
        xl = pd.ExcelFile(file_path, engine="pyxlsb")
        # Проверяла на том же большом файле (см. calamine), который пересохранила в xlsb.
        # Получилось 77 сек для способа через df и 72 сек для перебора строк
        #for sheet in xl.sheet_names:
            #df = xl.parse(sheet)
            #sheets_dict[sheet] = df.shape
        wb: Any= xl.book
        for sheet in xl.sheet_names:
            with wb.get_sheet(sheet) as ws:
                max_row = 0
                max_col = 0

                # Перебираем строки.
                # Метод rows() отдает ячейки. В pyxlsb индексы в ячейках (cell.r и cell.c) 0-based
                for row in ws.rows():
                    if row:
                        # Берем индекс строки из первой ячейки текущего ряда (+1 для перевода в количество)
                        max_row = max(max_row, row[0].r + 1)

                        # Ищем самую правую заполненную ячейку в этой строке
                        for cell in row:
                            if cell.v is not None:  # Проверяем, что в ячейке есть значение
                                max_col = max(max_col, cell.c + 1)

                sheets_dict[sheet] = (max_row, max_col)
        xl.close()


    return sheets_dict

#gc.collect()
#start_time = time.perf_counter()

#get_excel_info(FILE_PATH, "calamine")

#end_time = time.perf_counter()
#execution_time = end_time - start_time
#print(round(execution_time, 2))


#########################################################
# Обзор большого файла данных Excel                     #
# (листы, количество строк и столбцов, первые 30 строк) #
#########################################################
def _get_excel_info_from_calamine (file_path) -> dict:
    preview_data = {}
    try:
        excel_file = pd.ExcelFile(file_path, engine='calamine')
        workbook = excel_file.book

        for sheet in excel_file.sheet_names:
            # Использование getattr полностью скрывает метод от линтера IDE,
            # но для Python это прямой и быстрый вызов метода get_sheet_size
            total_rows, total_cols = getattr(workbook, 'get_sheet_size')(sheet)

            # Читаем строго первые 30 строк для таблицы предпросмотра
            df_preview = pd.read_excel(
                file_path,
                sheet_name=sheet,
                engine='calamine',
                nrows=30,
                header=None
            )

            preview_data[sheet] = {
                "df": df_preview,
                "total_rows": total_rows,
                "total_cols": total_cols
            }

    except Exception as e:
        print(f"Ошибка при генерации превью: {e}")

    return preview_data

####################################################
# Обзор файла данных CSV (кодировка, разделитель,  #
# количество строк и столбцов, флаг заголовка)     #
# первоначальный вариант с приблизительным         #
# определением количества строк через размер файла #
####################################################
def _get_csv_info(path: str) -> CsvConfig:
    # Получаем точный размер файла на диске
    try:
        file_size_bytes = os.path.getsize(path)
    except FileNotFoundError:
        return CsvConfig(review_status=False, message="Файл не найден или недоступен.")

    if file_size_bytes == 0:
        return CsvConfig(review_status=False, message="Файл пуст.")

    # Перехватываем битые строки в CSV
    bad_lines_list = []
    def handle_bad_lines(bad_line):
        # bad_line — это список элементов строки, которую не удалось распарсить
        bad_lines_list.append(bad_line)
        # Возвращаем None, чтобы Pandas пропустил эту строку в финальном DataFrame
        return None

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
            return CsvConfig(review_status=False, message="Файл пуст.")

        sniffer = csv.Sniffer()
        try:
            dialect = sniffer.sniff(sample, delimiters=",;\t")
            # Проверяем, есть ли заголовки (True/False)
            has_header = sniffer.has_header(sample)
        except csv.Error:
            dialect = csv.excel
            dialect.delimiter = ";"
            has_header = False  # Если структура сложная, безопаснее считать, что заголовков нет

    # Считаем примерный вес строк (первые 100 строк)
    with open(path, encoding=encoding, errors="ignore") as f:
        reader = csv.reader(f, dialect)

        sample_rows_count = 0
        sample_bytes_count = 0
        num_cols = 0

        for row in reader:
            if sample_rows_count == 0:
                num_cols = len(row)

            # Оценка веса строки в байтах
            row_length = sum(len(cell) for cell in row) + len(row) + 2
            sample_bytes_count += row_length
            sample_rows_count += 1

            if sample_rows_count >= 100:
                break

        if sample_rows_count == 0:
            avg_row_size = 1
            estimated_rows = 0
        else:
            avg_row_size = sample_bytes_count / sample_rows_count
            estimated_rows = round(file_size_bytes / avg_row_size)

    # Возвращаем полный набор параметров
    return CsvConfig(
            review_status = True,
            message = "Обзор файла выполнен успешно.",
            rows = estimated_rows,
            cols = num_cols,
            encoding = encoding,
            separator = dialect.delimiter,
            has_header = has_header
             )

###############################
# Очистка данных в QTableView #
# (после больших файлов)      #
###############################
# первый вариант
def _clear_tabwidget (tab_widget: QTabWidget): # # type: ignore
    if tab_widget.count() == 0:
        return
    for i in range(tab_widget.count()):
        tab = tab_widget.widget(i)
        if tab is None:
            continue
        for table in tab.findChildren(QTableView):
            model = table.model()
            table.setModel(None)
            if model is not None:
                if isinstance(model, DataToPandas):
                    model.clear_data()
                if model.parent() is None:
                    model.deleteLater()
        tab.setParent(None)
        tab.deleteLater()

    tab_widget.clear()
    # Выполняем удаление данных из модели незамедлительно
    # (возможно это избыточно, надо посмотреть)
    QApplication.processEvents() # type: ignore
    # Принудительно вызываем сборщик мусора
    # (возможно это избыточно, надо посмотреть)
    gc.collect()

############################################################
# Получение данных из Excel файла с учетом нового загловка #
############################################################
def _get_excel_data(excel_config: DataConfig, count_rows: int | None) -> dict:
    if excel_config is not None:
        file_path = excel_config.file_path
        new_headers = excel_config.new_headers
        engine = excel_config.engine
    else:
        return
    sheets_list = list(new_headers.keys())
    # Читаем файл
    excel_sheets = pd.read_excel(file_path, sheets_list, nrows=count_rows, engine=engine, header=None) # type: ignore
    result_sheets_dict = {}
    for sheet_name, df in excel_sheets.items():
        set_new_header(df, excel_config, sheet_name)
        # Результат в виде простого словаря:
        # имя листа: DataFame
        result_sheets_dict[sheet_name] = df
    return result_sheets_dict


###########################################
# Загрузка файла CSV                      #
# (для главного окна и для предпросмотра) #
###########################################
def _get_csv_file(csv_config: DataConfig, count_rows: int | None) -> dict | None:
    if csv_config is not None:
        file_path = csv_config.file_path
        engine = csv_config.engine
        csv_name = csv_config.csv_name
    else:
        return
    # Перехватываем битые строки в CSV
    bad_lines_list: list[list[str]] = []
    def handle_bad_lines(bad_line):
        # bad_line — это список элементов строки, которую не удалось распарсить
        bad_lines_list.append(bad_line)
        # Возвращаем None, чтобы Pandas пропустил эту строку в финальном DataFrame
        return None

    # Читаем файл
    # можно добавить names=range(csv_config.cols), если в данных большие куски с разным количеством столбцов
    # при условии, что csv_config.cols будет определяться, как максимальное количество колонок из всего файла
    df = pd.read_csv(file_path, sep=csv_config.csv_separator, encoding=csv_config.csv_encoding,
                        nrows=count_rows, header=None, on_bad_lines=handle_bad_lines, engine=engine) # type: ignore

    set_new_header(df, csv_config, csv_name)
    return {'bad_lines_list': bad_lines_list, csv_name: df}


##################################
# Начальная загрузка файла Excel #
##################################
def _load_excel(self):
    self.view.tabData.clear()
    self.view.tabInfo.clear()
    try:
        if self.data_config is not None:
            file_path = self.data_config.file_path
            nrows= self.count_rows
            engine = self.data_config.engine
            sheets_list = list(self.data_config.sheets_dict.keys())

            # Определяем ширину для таблиц
            width_table = self.estimated_width - self.view.frRight.minimumWidth()

            # Читаем файл Excel
            excel_sheets = pd.read_excel(file_path, sheets_list, engine=engine, nrows=nrows, header=None) # type: ignore
            for sheet_name, df in excel_sheets.items():
                # Вывод листов Excel на закладки
                df = clear_df(df)
                if df.empty:
                    continue
                cur_table = set_model_to_table(df, width_table)
                if cur_table is not None:
                    self.view.tabData.addTab(cur_table, str(sheet_name))
                    # Создание закладок для информации
                    cur_ptxt_info = QPlainTextEdit() # type: ignore
                    cur_ptxt_info.setReadOnly(True)
                    cur_ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                    cur_ptxt_info.setPlainText(str(get_info_sheet_text(self.data_config, sheet_name)))
                    self.view.tabInfo.addTab(cur_ptxt_info, str(sheet_name))

            # Устанавливаем закладки на нулевые позиции
            self._current_idx_tabs = 0
            if self.view.tabData.count() > 0:
                self.view.tabData.setCurrentIndex(0)
            if self.view.tabInfo.count() > 0:
                self.view.tabInfo.setCurrentIndex(0)
        else:
            return
    except Exception as e:
        QMessageBox.critical(self.view, "Ошибка", f"При загрузке файла Excel произошла ошибка:\n {e}") # type: ignore

################################
# Начальная загрузка файла CSV #
################################
def _load_csv(self):
    self.view.tabData.clear()
    self.view.tabInfo.clear()
    try:
        if self.data_config is not None:
            #sheet_name = os.path.basename(self.data_config.file_path)
            csv_name = self.data_config.csv_name
            result_load = get_csv_file(self.data_config, self.count_rows)
            if result_load is None or result_load[csv_name] is None:
                return QMessageBox.critical(self.view, 'Ошибка', f'Не удалось загрузить файл для предпросмотра:\n{self.data_config.file_path}') # type: ignore
            df = result_load['df']
            df = clear_df(df)
            if df.empty:
                return QMessageBox.warning(self.view, 'Предупреждение', 'Пустой файл.') # type: ignore

            # Определяем ширину таблицы
            width_table = self.estimated_width - self.view.frRight.minimumWidth()

            table = set_model_to_table(df, width_table)
            if table is not None:
                self.view.tabData.addTab(table, csv_name)
                # Создание закладки для информации
                ptxt_info = QPlainTextEdit() # type: ignore
                ptxt_info.setReadOnly(True)
                ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                txt = get_info_sheet_text(self.data_config, csv_name)
                if txt is not None:
                    ptxt_info.setPlainText(txt)
                self.view.tabInfo.addTab(ptxt_info, csv_name)
        else:
            return
    except Exception as e:
        QMessageBox.critical(self.view, 'Ошибка', f'При загрузке файла CSV произошла ошибка:\n {e}') # type: ignore


###################################################
# Быстрый подсчет строк в файле Excel (ИИ Google) #
# (вариант подсчета общего количества строк)      #
###################################################
def _fast_excel_row_count(file_path: str) -> int:
    total_rows = 0
    with zipfile.ZipFile(file_path, 'r') as z:
        # Находим все файлы листов внутри архива
        sheet_files = [
            f for f in z.namelist()
            if f.startswith('xl/worksheets/sheet') and f.endswith('.xml')
        ]

        for sheet in sheet_files:
            with z.open(sheet) as f:
                # Читаем файл чанками по 1 МБ, чтобы не тратить RAM
                while chunk := f.read(1024 * 1024):
                    total_rows += chunk.count(b'<row ')

    return total_rows

###################################
# Вариант загрузки CSV с очисткой #
###################################
def _load_clean_csv(filepath: str, sep: str = ";") -> pd.DataFrame:
    bad_lines_log = []
    # Кастомный обработчик для отлова строк с лишними разделителями
    def handle_bad_lines(bad_line: list[str]):
        bad_lines_log.append(bad_line)
        return None  # Пропускаем строку, чтобы не ронять скрипт
    # Список значений, которые нужно считать пустыми (NaN)
    custom_na = ["", " ", "null", "NULL", "None", "nan", "NaN", "-", "N/A", "n/a"]
    df = pd.read_csv(
        filepath,
        sep=sep,
        engine="python",             # Нужен для работы функции в on_bad_lines
        index_col=False,             # Защита от сдвига данных в индекс
        on_bad_lines=handle_bad_lines,
        skip_blank_lines=True,       # Игнорируем пустые строки (\n)
        skipinitialspace=True,       # Убираем пробелы сразу после разделителя
        na_values=custom_na,         # Унифицируем пустые значения
        keep_default_na=True,
        dtype=str                    # Читаем всё как строки, чтобы безопасно почистить пробелы
    )
    # 1. Чистим пробелы в названиях самих колонок
    df.columns = df.columns.str.strip()
    # 2. Удаляем пробелы с обеих сторон во всех ячейках
    df = df.map(lambda x: x.strip() if isinstance(x, str) else x)
    # 3. Заменяем оставшиеся пустые строки (после strip) на честный NaN
    df = df.replace(r"^\s*$", pd.NA, regex=True)
    # 4. Удаляем строки, которые состояли только из разделителей (;;;) или пробелов
    df = df.dropna(how="all")
    # Выводим отчет, если нашлись строки с лишними колонками
    if bad_lines_log:
        print(f"Внимание! Отброшено строк с лишними колонками: {len(bad_lines_log)}")
        # При необходимости можно сохранить bad_lines_log в отдельный файл
    return df


###################################
# Класс потока загрузки CSV файла #
###################################
class _CsvLoaderThread(QThread):
    # Сигналы для связи с главным окном
    progress_changed = Signal(int)       # Передает процент выполнения (0-100)
    loading_finished = Signal(dict)      # Передает итоговый словарь с DataFrame и битыми строками

    def __init__(self, data_config: DataConfig):
        super().__init__()
        self.data_config = data_config

    def run(self):
        bad_lines_list: list[list[str]] = []

        def handle_bad_lines(bad_line: list[str]) -> None:
            bad_lines_list.append(bad_line)
            return None
        #quoting_mode = self.info_dict.get("quoting", csv.QUOTE_MINIMAL)

        # Читаем порциями, например, по 5000 строк, чтобы интерфейс часто обновлялся
        chunk_size = 5000
        chunks_list = []
        rows_read = 0
        # Получаем итератор pandas
        try:
            reader: Iterator[pd.DataFrame] = pd.read_csv(self.data_config.file_path, sep=self.data_config.csv_separator,
                                                        encoding=self.data_config.csv_encoding, header=None,
                                                        on_bad_lines=handle_bad_lines, engine='python', chunksize=chunk_size )
            sheet_name = os.path.basename(self.data_config.file_path)
            total_rows = self.data_config.sheets_dict[sheet_name][0]

            for chunk in reader:
                # chunk — это DataFrame на 5000 строк (или меньше в конце файла)
                chunks_list.append(chunk)
                rows_read += len(chunk)
                # Считаем процент (ограничиваем 95%, чтобы 100% было только при полном завершении)
                if total_rows > 0:
                    percent = min(int((rows_read / total_rows) * 100), 95)
                    self.progress_changed.emit(percent)  # Отправляем процент в главное окно

            # Объединяем все чанки в один DataFrame
            df = pd.concat(chunks_list, ignore_index=True) if chunks_list else pd.DataFrame()
        except Exception as e:
            # На случай критической ошибки
            df = pd.DataFrame()
            return

        # 95% и отправка результата
        self.progress_changed.emit(95)
        self.loading_finished.emit({'bad_lines_list': bad_lines_list, 'df': df, 'csv_config': self.data_config})
        return


##########################################################################
# Обработка сигнала от потока прогрессбара DataLoaderThread              #
# (выполнится, когда файл полностью прочитается (прогресс бар будет 95%) #
##########################################################################
# Первоначальный вариант для больших CSV
        @Slot(dict)
        def on_loading_complete(self, result: dict):
            # Блокируем элементы управления
            set_enabled_controls(self.view, False)
            # Запускаем стандартное окно ожидания
            progress = QProgressDialog("Вывод данных в таблицу...", "", 0, 0, self.view)
            progress.setWindowTitle("Ожидайте...")
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.setCancelButton(None)               # Убираем кнопку отмены
            progress.setMinimumDuration(0)               # Показывать окно мгновенно, без задержки
            progress.show()
            # Просим Qt перерисовать экран и отобразить окно незамедлительно,
            QApplication.processEvents()


            df = result['df']
            bad_lines_list = result['bad_lines_list']
            csv_config = result['csv_config']

            print(f"Загрузка завершена! Успешно прочитано строк: {len(df)}")
            print(f"Найдено битых строк: {len(bad_lines_list)}")

            QTimer.singleShot(200, lambda: self.table_render(df, bad_lines_list, csv_config, progress))


##############################################
# Отрисовка таблицы с большим объемом данных #
##############################################
# первоначальный вариант для больших CSV
def _table_render(self, df: pd.DataFrame, bad_lines_list: list, data_config: DataConfig, progress: QProgressDialog):
    # Устанавливаем заголовок, если он есть
    df = set_new_header(df, data_config, data_config.csv_name)
    # Очищаем закладки tabData
    clear_tabwidget(self.view.tabData)
    # Выводим информацию на закладки
    table = set_model_to_table(df, self.width_table)
    if table is not None:
        self.view.tabData.addTab(table, data_config.csv_name)
        self.view.leChoiceFile.setText(self.file_path)
        self.view.progressBar.setVisible(False)
    # Закрываем окно ожидания
    progress.close()
    # Разблокируем элементы управления
    set_enabled_controls(self.view, True)
    # Возвращаем правильное состояние чекбокса Загружать все листы
    current_file_type = self.view.cbxFileType.currentText()
    self.on_chb_file_type_changed(current_file_type)

    # Если есть битые строки
    if len(bad_lines_list) > 0:
        QMessageBox.warning(self.view, 'Предупреждение',
                            f'При загрузке файла\n{self.file_path}\n'
                            f'обнаружены строки, не соответствующие общему формату.')

#####################################
# Примерное обновление прогрессбара #
#####################################
# первоначальный вариант с количеством строк
def _simulate_progress(self, total_rows: int):
    # Плавно обновляет прогресс до 95% исходя из средней скорости calamine (~450 тыс. строк/сек)
    estimated_seconds = max(0.5, self.total_rows / 450_000)
    start_time = time.time()

    while self._is_loading:
        elapsed = time.time() - start_time
        ratio = min(elapsed / estimated_seconds, 0.95)
        # Масштабируем диапазон от 15% до 95%
        current_percent = int(ratio * 95)
        self.progress_changed.emit(current_percent)
        time.sleep(0.15)

##############################################
# Очистка DataFrame (пустые строки, столбцы) #
##############################################
# Первоначальный вариант
def _clear_df(df: pd.DataFrame)-> pd.DataFrame:
    # Поиск колонок со скрытыми пробелами, \t и \n
    for col in df.columns:
        # Проверяем только текстовые колонки
        if pd.api.types.is_object_dtype(df[col]) or pd.api.types.is_string_dtype(df[col]):
            # Хитрый синтаксис без if от ИИ Google
            # (векторизация - работает сразу со всем столбцом, а не построчно).
            # Если очистить строку от пробелов (.str.strip()), и её длина станет равна 0
            has_no_letters_or_digits = df[col].fillna("").astype(str).str.strip().str.len() == 0
            # То заменяем такие "пустые" ячейки на NaN
            df.loc[has_no_letters_or_digits, col] = pd.NA
    df = df.dropna(how='all', axis=0)
    df = df.dropna(how='all', axis=1)
    df = df.reset_index(drop=True)
    df.columns = pd.RangeIndex(stop=df.shape[1])
    return df

    def _clear_df(df: pd.DataFrame)-> pd.DataFrame:
        # Выбираем только текстовые (object или string) колонки
        str_cols = df.select_dtypes(include=['object', 'string']).columns
        if len(str_cols) > 0:
            # Заменяем пустые строки и строки только из пробелов/табуляций/переносов на np.nan
            df[str_cols] = df[str_cols].replace(r'^\s*$', np.nan, regex=True)
        # Удаляем полностью пустые строки и столбцы
        df = df.dropna(how='all', axis=0)
        df = df.dropna(how='all', axis=1)
        # Сбрасываем индексы только со строк (колонки не трогать!)
        df = df.reset_index(drop=True)
        #df.columns = pd.RangeIndex(stop=df.shape[1])
        return df



##################################################################
# Вывод данных на закладки одного или двух QTabWidget            #
# на входе словарь, полученный в результате util_data.get_data() #
# имя листа: df                                                  #
##################################################################
def _input_data_on_qtabwidget(width_table: int, data_config: DataConfig, data: dict, tabData: QTabWidget, tabInfo: QTabWidget | None) -> bool | None:
    if data is None or len(data) == 0:
        return False

    # Выводим данные на закладки
    for sheet_name, df in data.items():
        df = clear_df(df)
        if df.empty:
            continue
        cur_table = set_model_to_table(df, width_table)
        if cur_table is not None:
            tabData.addTab(cur_table, str(sheet_name))
            if tabInfo is not None and data_config is not None:
                # Создание закладок для информации
                cur_ptxt_info = QPlainTextEdit()
                cur_ptxt_info.setReadOnly(True)
                cur_ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                cur_ptxt_info.setPlainText(str(get_info_sheet_text(data_config, sheet_name)))
                tabInfo.addTab(cur_ptxt_info, str(sheet_name))
    return True

###############################
# Очистка данных в QTableView #
# (после больших файлов)      #
###############################
def _clear_tabwidget (tab_widget: QTabWidget):
    if tab_widget.count() == 0:
        return
    for i in range(tab_widget.count()):
        tab = tab_widget.widget(i)
        if tab is None:
            continue
        for table in tab.findChildren(QTableView):
            model = table.model()
            table.setModel(None)
            if model is not None:
                if isinstance(model, DataToPandas):
                    model.clear_data()
                if model.parent() is None:
                    model.deleteLater()
        tab.setParent(None)
        tab.deleteLater()

    tab_widget.clear()
    # Выполняем удаление данных из модели незамедлительно
    # (возможно это избыточно, надо посмотреть)
    QApplication.processEvents()
    # Принудительно вызываем сборщик мусора
    # (возможно это избыточно, надо посмотреть)
    gc.collect()


    # Вариант переопределения метода setData для кастомной модели DataToPandas
    ####################################################################
    # Записывает новое значение в ячейку DataFrame и обновляет таблицу #
    # с учётом типа столбца и пустых значений                          #
    ####################################################################
    def setData(self, index: QModelIndex, value, role: int = Qt.ItemDataRole.EditRole) -> bool:
        """Записывает новое значение в ячейку DataFrame и обновляет таблицу."""
        if not index.isValid() or role != Qt.ItemDataRole.EditRole:
            return False

        row = index.row()
        col = index.column()

        # Сохраняем исходный тип данных столбца (число, дата или строка)
        col_dtype = self._data.dtypes.iloc[col]
        try:
            if pd.api.types.is_integer_dtype(col_dtype):
                value = int(value) if str(value).strip() != "" else 0
            elif pd.api.types.is_float_dtype(col_dtype):
                value = float(str(value).replace(",", ".")) if str(value).strip() != "" else 0.0
        except ValueError:
            return False  # Не даём записать буквы в числовой столбец

        # Правильная запись по числовым индексам в pandas DataFrame
        self._data.iloc[row, col] = value

        self.dataChanged.emit(index, index, [Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole])
        return True

# Кастомные классы отмены (Google)
# Отказалась в пользу единой группы стеков отмены для главного окна
    from PySide6.QtGui import QUndoCommand
    class UndoRedoEditRow(QUndoCommand):
        def __init__(self, model, row: int, old_values: list, new_values: list):
            super().__init__(f"Изменение строки {row}")
            self.model = model
            self.row = row
            self.old_values = old_values
            self.new_values = new_values

        def undo(self):
            """Откат (Ctrl+Z): возвращаем старые значения строки."""
            for col, val in enumerate(self.old_values):
                self.model.setData(self.model.index(self.row, col), val)

        def redo(self):
            """Применение / Повтор (Ctrl+Y): записываем новые значения."""
            for col, val in enumerate(self.new_values):
                self.model.setData(self.model.index(self.row, col), val)


class MoveRowToMainCommand(QUndoCommand):
    """Команда переноса очищенной строки из буфера в главную таблицу."""
    def __init__(self, buffer_model, buffer_row: int, raw_row_data, main_model, clean_row_data):
        super().__init__("перенос строки в таблицу")
        self.buffer_model = buffer_model
        self.buffer_row = buffer_row
        self.raw_row_data = raw_row_data      # копия исходной строки из буфера
        self.main_model = main_model
        self.clean_row_data = clean_row_data  # готовая строка для главной таблицы

    def redo(self):
        self.buffer_model.remove_row(self.buffer_row)
        self.main_model.append_row(self.clean_row_data)

    def undo(self):
        self.main_model.remove_last_row()
        self.buffer_model.insert_row(self.buffer_row, self.raw_row_data)


    ################################
    # Данные для отрисовки таблицы #
    ################################
    # вариант class DataToPandas(QAbstractTableModel):
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        # Обрабатываем обе роли, чтобы не терять сырые данные
        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole):
            row = index.row()
            col = index.column()
            val = self._data.iloc[row, col]
            # Если это NaN или None, возвращаем пустую строку
            if pd.isna(val):
                return ""
            return str(val)
        return None

