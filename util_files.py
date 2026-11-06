import csv
from pathlib import Path
import openpyxl
import xlrd
import pandas as pd
import os
from dataclasses import dataclass

######################################
# Класс для структуры словаря        #
# с обзорной информацией о CSV файле #
######################################
@dataclass
class CsvConfig:
    review_status: bool
    message: str
    rows: int = 0
    cols: int = 0
    encoding: str = "utf-8"
    separator: str = ";"
    has_header: bool = False

###############################
# Определяем расширение файла #
###############################
def get_extension(file_path: str) -> str:
    return Path(file_path).suffix.lower()


########################################
# Обзор файла данных Excel             #
# (листы, количество строк и столбцов) #
########################################
def get_excel_info(file_path: str) -> dict:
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

    # Считаем примерный вес строк (первые 100 строк)
    with open(path, "r", encoding=encoding, errors="ignore") as f:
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

#########################################################
# Обзор большого файла данных Excel                     #
# (листы, количество строк и столбцов, первые 30 строк) #
#########################################################
def get_excel_info_from_calamine (file_path) -> dict:
    preview_data = {}
    try:
        # Открываем файл через Pandas с быстрым движком Calamine
        excel_file = pd.ExcelFile(file_path, engine='calamine')
        workbook = excel_file.book  # Получаем доступ к метаданным Rust-движка без сторонних импортов
        
        for sheet in excel_file.sheet_names:
            # Получаем точные размеры сетки из метаданных листа
            total_rows, total_cols = workbook.get_sheet_size(sheet)
            
            # Читаем строго первые 30 строк "как есть" (без обработки заголовков)
            df_preview = pd.read_excel(
                file_path, 
                sheet_name=sheet, 
                engine='calamine', 
                nrows=30, 
                header=None
            )
            
            # Сохраняем всё в удобный словарь для диалога
            preview_data[sheet] = {
                "df": df_preview,
                "total_rows": total_rows,
                "total_cols": total_cols
            }
            
    except Exception as e:
        print(f"Ошибка при генерации превью Excel: {e}")
        
    return preview_data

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
        df = df.iloc[row_skip+1:]
        df = df.reset_index(drop=True)
    df.columns = pd.RangeIndex(stop=df.shape[1])
    return df

############################################################
# Получение данных из Excel файла с учетом нового загловка #
############################################################
def get_excel_data(file_path: str, new_header: dict, rows_old_header: dict) -> dict:
    sheets_list = list(new_header.keys()) 
    # Читаем весь файл
    excel_sheets = pd.read_excel(file_path, sheets_list, header=None)
    result_sheets_dict = {}
    for sheet_name, df in excel_sheets.items():
        # Определяем сколько пропустить строк сверху
        row_skip = rows_old_header[sheet_name][-1]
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


######################
# Загрузка файла CSV #
######################
def get_csv_file(file_path, new_header: dict | None, count_rows: int | None, csv_config: CsvConfig) -> dict | None:
    # Перехватываем битые строки в CSV
    bad_lines_list: list[list[str]] = []
    def handle_bad_lines(bad_line):
        # bad_line — это список элементов строки, которую не удалось распарсить
        bad_lines_list.append(bad_line)
        # Возвращаем None, чтобы Pandas пропустил эту строку в финальном DataFrame
        return None
    
    df = pd.read_csv(file_path, sep=csv_config.separator, encoding=csv_config.encoding, 
                        nrows=count_rows, header=None, on_bad_lines=handle_bad_lines, engine='python') 
    if new_header is not None:
        df = clear_df(df, row_skip=1)
        # Получаем список с заголовком
        new_header_list = new_header.get('csv')
        if new_header_list is not None and len(new_header_list) == len(df.columns):
            df.columns = new_header_list
    else:
        df = clear_df(df)
    # можно добавить names=range(csv_config.cols), если данные начинаются не с нулевой строки 
    # при условии, что csv_config.cols будет определяться, как максимум от нескольких фрагментов
    return {'bad_lines_list': bad_lines_list, 'df': df}