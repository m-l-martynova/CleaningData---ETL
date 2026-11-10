from pathlib import Path
import xlrd, csv, json
import pandas as pd
import os
from dataclasses import dataclass, field, asdict
from typing import cast, Any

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
# Класс для настроек чтения файлов     #
########################################
@dataclass
class ParserConfig:
    search_dimension: bool = True
    engine: str = "openpyxl"
    count_rows_preview: int | None = 30
    
    # Сохраняет текущие настройки в файл JSON
    def save_to_json(self, file_path: str) -> None:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(asdict(self), f, ensure_ascii=False, indent=4)

    #Загружает настройки из JSON
    @classmethod
    def load_from_json(cls, file_path: str) -> 'ParserConfig':
        if not os.path.exists(file_path):
            default_config = cls()
            default_config.save_to_json(file_path)
            return default_config

        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return cls(**data)


###############################
# Определяем расширение файла #
###############################
def get_extension(file_path: str) -> str:
    return Path(file_path).suffix.lower()


########################################
# Обзор файла данных Excel             #
# (листы, количество строк и столбцов) #
########################################
def get_excel_info(file_path: str, parser_config: ParserConfig) -> ExcelConfig:
    path = Path(file_path)
    try:
        if not path.exists():
            return ExcelConfig(review_status=False, message="Файл не найден или недоступен.")
        if os.path.getsize(path) == 0:
            return ExcelConfig(review_status=False, message="Файл пуст.")
    except Exception as e:
        return ExcelConfig(review_status=False, message=f"Ошибка доступа к файлу: {e}")
        
    xl = None
    sheets_dict = {}
    engine = parser_config.engine
    search_dimension = parser_config.search_dimension
    if engine == "xlrd":
        # Т.к. количество строк в .xls ограничено около 65 тыс.
        # всегда определяем размерность (хотя если страниц очень много, то будет долго)
        wb = xlrd.open_workbook(str(path), on_demand=True)
        for sheet_name in wb.sheet_names():
            sheet = wb.sheet_by_name(sheet_name)
            if sheet.nrows > 0:
                sheets_dict[sheet_name] = (sheet.nrows, sheet.ncols)
    else:
        xl = pd.ExcelFile(file_path, engine=engine) # type: ignore
        if not xl.sheet_names:
            return ExcelConfig(review_status=False, message="В файле нет листов.")
        if search_dimension == False:
            # Данный режим рекомендуется если движок calamine и расширение файла .xlsx 
            # Предполагаем, что файл большой и определять у него количество строк и столбцов долго
            # Не тратим время и выдаем только названия листов
            sheets_dict = {sheet: ('не определено', 'не определено') for sheet in xl.sheet_names}
        else:
            wb: Any = xl.book
            if engine == 'calamine':
                    # Сочетание движка calamine и расширение файла .xlsb 
                    # дает прирост в скорости примерно в 2 раза 
                    for sheet in xl.sheet_names:
                        # Получаем объект листа метод calamine
                        calamine_sheet = wb.get_sheet_by_name(sheet)
                        # В Python-версии calamine данные преобразуются в список списков (матрицу)
                        # используем метод to_python() без загрузки строк в DataFrame
                        # Данный способ самый быстрый, особенно для .xlsb
                        data = calamine_sheet.to_python(skip_empty_area=False)
                        rows_count = len(data)
                        cols_count = len(data[0]) if rows_count > 0 else 0
                        if rows_count > 0:
                            sheets_dict[sheet] = (rows_count, cols_count)

            if engine == "openpyxl":
                # Время на чтение информации о размерности 
                # практически одинаковое, что и без размерности
                for sheet in xl.sheet_names:
                    ws = wb[sheet]
                    rows_count = ws.max_row
                    cols_count = ws.max_column if rows_count > 0 else 0
                    if rows_count > 0:
                        sheets_dict[sheet] = (rows_count, cols_count)

            if engine == "pyxlsb":
                # Время существенно выше чем для openpyxl аналогичного файла формата.xlsx 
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
                                        
                        if max_row > 0:
                            sheets_dict[sheet] = (max_row, max_col)
        if xl is not None:
            xl.close()
    if sheets_dict is None:
        return ExcelConfig(review_status=False, message="Файл пустой.")
    return ExcelConfig(
                    review_status=True, 
                    message='Файл проанализирован успешно.',
                    engine=engine,
                    search_dimension=search_dimension,
                    sheets_dict=sheets_dict
                    )

    
###################################################
# Обзор файла данных CSV (кодировка, разделитель, #
# количество строк и столбцов, флаг заголовка)    #
###################################################
def get_csv_info(path: str) -> CsvConfig:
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
        with open(path, "r", encoding="utf-8") as f:
            f.read(2048)
    except UnicodeDecodeError:
        encoding = "windows-1251"

    # Анализируем кусочек файла (разделитель и заголовки)
    with open(path, "r", encoding=encoding, errors="ignore") as f:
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
        separator = dialect.delimiter
    
    # Подсчет строк по количеству переновос строки \n
    count_lines = 0
    with open(path, 'rb') as f:
        while chunk := f.read(1024 * 1024):
            count_lines = count_lines + chunk.count(b'\n')  

    # Подсчет колонок для первой строки с данными, разделенными separator
    comment_char = '#'
    with open(path, 'r', encoding=encoding, newline='') as f:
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

    # Возвращаем полный набор параметров
    return CsvConfig(
            review_status = True,
            message = "Обзор файла выполнен успешно.",
            rows = count_lines,
            cols = count_cols,
            encoding = encoding,
            separator = separator,
            has_header = has_header
             )


###############################################################
# Очистка DataFrame (пустые строки, столбцы, пропуск шапки) #
###############################################################
def clear_df(df: pd.DataFrame, row_skip: int=0)-> pd.DataFrame:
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
    # row_skip использовать для пропуска строки с новым заголовком при условии, 
    # что на всех этапах данные очищаются этой функцией, т.е. df = clear_df(df)
    # (в остальных случаях при вызове функции row_skip уменьшать на 1)
    if row_skip > 0:
        df = df.iloc[row_skip:]
        df = df.reset_index(drop=True)
    df.columns = pd.RangeIndex(stop=df.shape[1])
    return df


############################################################
# Получение данных из Excel файла с учетом нового загловка #
############################################################
def get_excel_data(file_path: str, excel_config: ExcelConfig) -> dict:
    if excel_config is not None:
        new_header = excel_config.new_header
        rows_old_header = excel_config.rows_old_header
        engine = excel_config.engine
        count_rows = excel_config.count_rows
    else:
        return
    sheets_list = list(new_header.keys()) 
    # Читаем файл
    excel_sheets = pd.read_excel(file_path, sheets_list, nrows=count_rows, engine=engine, header=None) # type: ignore
    result_sheets_dict = {}
    for sheet_name, df in excel_sheets.items():
        # Определяем сколько пропустить строк сверху
        if new_header is not None and len(new_header)>0:
            row_skip = rows_old_header[sheet_name][-1] + 1
        # Получаем список с заголовком
        new_header_list = new_header.get(sheet_name)
        # Читаем текущий лист
        if row_skip>0:
            df = clear_df(df, row_skip)
        else:
            df = clear_df(df)
        if new_header_list is not None and len(df.columns) > len(new_header_list):
            difference = len(df.columns) - len(new_header_list)
            for _ in range(difference):
                new_header_list.append(None)
        if new_header_list is not None and len(new_header_list) == len(df.columns):
            df.columns = new_header_list
        # Результат в виде простого словаря:
        # имя листа: DataFame
        result_sheets_dict[sheet_name] = df
    return result_sheets_dict


###########################################
# Загрузка файла CSV                      #
# (для главного окна и для предпросмотра) #
###########################################
def get_csv_file(file_path, csv_config: CsvConfig, mode_previw: bool = False) -> dict | None:
    if csv_config is not None:
        new_header = csv_config.new_header
        rows_old_header = csv_config.rows_old_header
        if mode_previw:
            count_rows = csv_config.count_rows_preview
        else:
            count_rows = csv_config.count_rows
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
    df = pd.read_csv(file_path, sep=csv_config.separator, encoding=csv_config.encoding, 
                        nrows=count_rows, header=None, on_bad_lines=handle_bad_lines, engine='python') 
    
    # Устанавливаем заголовок, если он есть
    if new_header is not None and len(new_header) > 0:
        # Определяем сколько пропустить строк сверху
        row_skip = rows_old_header['csv'][-1] + 1
        df = clear_df(df, row_skip)
        # Получаем список с заголовком
        new_header_list = new_header.get('csv')
        if new_header_list is not None and len(new_header_list) == len(df.columns):
            df.columns = new_header_list
    else:
        df = clear_df(df)
    return {'bad_lines_list': bad_lines_list, 'df': df}