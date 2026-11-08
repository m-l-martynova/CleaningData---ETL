# Разные функции
import xlrd
from pathlib import Path
import openpyxl
import os
import pandas as pd
from typing import Any
import gc
import time
import openpyxl, xlrd
from python_calamine import CalamineWorkbook
from typing import cast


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
def get_excel_info_calamine(file_path: str, engine: str) -> dict | None:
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
def get_excel_info(file_path: str, engine: str) -> dict | None:
    print('start')
    path = Path(file_path)
        
    sheets_dict = {}
    if engine == 'calamine':
        start_time = time.perf_counter()
        wb = CalamineWorkbook.from_path(path)
        end_time = time.perf_counter()
        execution_time = end_time - start_time
        print(round(execution_time, 2))

        sheets_dict = {}

        #xl = pd.read_excel(file_path, engine='calamine')
        #for name, df in xl.items():
            #sheets_dict[name] = df.shape

        xl = pd.ExcelFile(file_path, engine='calamine')
        print(xl.sheet_names)
        #for sheet_name in xl.sheet_names:
            # Парсим лист — это не полная загрузка, а только метаинформация
            #df = xl.parse(sheet_name)
            #sheets_dict[sheet_name] = df.shape
    
        #for name in wb.sheet_names:
         #   r = wb.get_sheet_by_name(name).height
          #  c = wb.get_sheet_by_name(name).width
           # sheets_dict[name] = (r, c)
        print(sheets_dict)
    
    if engine == "openpyxl":
        xl = pd.ExcelFile(file_path, engine="openpyxl")
        wb: Any = xl.book
        for sheet in xl.sheet_names:
            ws = wb[sheet]
            rows_count = ws.max_row
            cols_count = ws.max_column if rows_count > 0 else 0
            sheets_dict[sheet] = (rows_count, cols_count)
        print(sheets_dict)
        xl.close()
    if engine == "xlrd":
        wb = xlrd.open_workbook(str(path), on_demand=True)
        for sheet_name in wb.sheet_names():
            sheet = wb.sheet_by_name(sheet_name)
            sheets_dict[sheet_name] = (sheet.nrows, sheet.ncols)
        print(sheets_dict)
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
def get_excel_info_from_calamine (file_path) -> dict:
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

