import csv
from pathlib import Path
import openpyxl
import xlrd
import pandas as pd
import os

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
def get_csv_info(path: str) -> dict:
    # Получаем точный размер файла на диске
    try:
        file_size_bytes = os.path.getsize(path)
    except FileNotFoundError:
        return {"status": "failure", "message": "Файл не найден или недоступен."}

    if file_size_bytes == 0:
        return {
            "status": "failure", "message": "Файл пуст.",
            "rows": 0, "cols": 0, 
            "encoding": "utf-8", "separator": ";", "has_header": False
        }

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
            return {
                "status": "failure", "message": "Файл пуст.",
                "rows": 0, "cols": 0, 
                "encoding": encoding, "separator": ";", "has_header": False
            }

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
    return {
            "status": "success",
            "message": "Файл загружен успешно:",
            "rows": estimated_rows,
            "cols": num_cols,
            "encoding": encoding,
            "separator": dialect.delimiter,
            "has_header": has_header
        }

###############################################################
# Очистка DataFrame (пустые строки, столбцы, пропуск шапки) #
###############################################################
def clear_df(df: pd.DataFrame, row_skip: int=0)-> pd.DataFrame:
    if row_skip > 0:
        df = df.iloc[row_skip+1:]
    df = df.dropna(how='all', axis=0)
    df = df.dropna(how='all', axis=1)
    df = df.reset_index(drop=True)
    df.columns = pd.RangeIndex(df.shape[1])
    return df

############################################################
# Получение данных из Excel файла с учетом нового загловка #
############################################################
def get_excel_data(file_path: str, new_header: dict, rows_old_header: dict) -> dict:
    sheets_list = list(new_header.keys()) 
    excel_sheets = pd.read_excel(file_path, sheets_list, header=None)
    result_sheets_dict = {}
    for sheet_name, df in excel_sheets.items():
        row_skip = rows_old_header[sheet_name][-1]
        new_header_list = new_header.get(sheet_name)
        df = clear_df(df, row_skip=6)
        if new_header_list is not None and len(new_header_list) == len(df.columns):
            df.columns = new_header_list
        result_sheets_dict[sheet_name] = df

    return result_sheets_dict


# Загрузка файла CSV
def load_csv(file_path):
    print('csv')