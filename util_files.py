import csv
from pathlib import Path
import openpyxl
import xlrd
import pandas as pd

###############################
# Определяем расширение файла #
###############################
def get_extension(file_path: str) -> str:
    return Path(file_path).suffix.lower()

###########################################################
# Обзор файла данных (листы, количество строк и столбцов) #
###########################################################
def get_file_info(file_path: str) -> dict:
    path = Path(file_path)
    ext = path.suffix.lower()
    # Формат .xlsx        
    if ext == ".xlsx":
        wb = openpyxl.load_workbook(path, read_only=True)
        result = {
            sheet: (wb[sheet].max_row, wb[sheet].max_column)
            for sheet in wb.sheetnames
        }
        wb.close()
        return result
    # Формат .xls
    elif ext == ".xls":
        wb = xlrd.open_workbook(str(path), on_demand=True)
        result = {}
        for sheet_name in wb.sheet_names():
            sheet = wb.sheet_by_name(sheet_name)
            result[sheet_name] = (sheet.nrows, sheet.ncols)
        return result
    # Фрмат .csv
    elif ext == ".csv":
        # Определяем кодировку (пробуем utf-8, если падает — берем windows-1251)
        encoding = "utf-8"
        try:
            with open(path, "r", encoding="utf-8") as f:
                f.read(2048)
        except UnicodeDecodeError:
            encoding = "windows-1251"

        # Читаем кусочек файла для определения разделителя (диалекта)
        with open(path, "r", encoding=encoding, errors="ignore") as f:
            # 4 КБ обычно более чем достаточно
            sample = f.read(4096)  
            if not sample:
                # Файл пустой
                return {"CSV_Sheet": (0, 0)}  

            try:
                # Sniffer определяет разделитель
                dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
            except csv.Error:
                # Если файл нестандартный, ставим точку с запятой по умолчанию
                dialect = csv.excel
                dialect.delimiter = ";"

        # Построчно читаем размеры, используя найденный диалект
        num_rows = 0
        num_cols = 0
        with open(path, "r", encoding=encoding, errors="ignore") as f:
            reader = csv.reader(f, dialect)
            first_row = next(reader, None)
            if first_row is not None:
                num_cols = len(first_row)
                # Учитываем первую строку
                num_rows = 1  
                for _ in reader:
                    num_rows += 1

        return {"CSV_Sheet": (num_rows, num_cols)}        
    else:
        raise ValueError(f"Формат {ext} не поддерживается")

###############################################################
# Очистка файла Excel (пустые строки, столбцы, пропуск шапки) #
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