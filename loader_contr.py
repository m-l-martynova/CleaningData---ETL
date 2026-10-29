import pandas as pd
from views import DialogLoaderView
from cleaning_excel import ExcelToPandas
from PySide6.QtWidgets import (QTableView, QPushButton, QWidget, QMessageBox, QPlainTextEdit, QTabWidget, QHeaderView)
from PySide6.QtCore import QModelIndex, Qt
from collections import defaultdict

class DialogLoaderController:
    def __init__(self, file_path: str, dialog_view: DialogLoaderView):
        self.file_path = file_path
        self.view = dialog_view
        self._selected_rows_dict = defaultdict(list)

        self.view.btnApply.clicked.connect(self.on_apply_clicked)

        # Безопасно перенаправляем кнопку "ОК" из нижнего блока buttonBox.
        # Сначала пробуем отключить автозакрытие Дизайнера 
        # (чтобы не было ошибок, если оно не успело связаться)
        try:
            self.view.buttonBox.accepted.disconnect()
        except TypeError:
            pass # Если сигнал ещё не был ни к чему подключен, просто идем дальше
            
        # Подключаем кнопку OK
        self.view.buttonBox.accepted.connect(self.on_accept_clicked)        

    ##################################
    # Начальная загрузка файла Excel #
    ##################################
    def load_excel(self):
        try:
            excel_sheets= pd.ExcelFile(self.file_path)
            if not excel_sheets.sheet_names:
                QMessageBox.warning(self.view, 'Внимание', 'Пустой файл.')
                return
            self.view.tabExcel.clear() 
            for sheet_name in excel_sheets.sheet_names:
                df = excel_sheets.parse(sheet_name, nrows=30, header=None)
                df = df.dropna(how='all', axis=0)
                df = df.dropna(how='all', axis=1)
                df = df.reset_index(drop=True)
                df.columns = range(df.shape[1])
                
                cur_model = ExcelToPandas(df)
                cur_table = QTableView()
                cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
                cur_table.setModel(cur_model)
                cur_model.update_data(df)
                cur_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                self.view.tabExcel.addTab(cur_table, sheet_name)
        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка", f"При загрузке файла произошла ошибка:\n {e}")

    #####################################
    # Создание матрицы выделенных ячеек #
    #####################################
    def create_rows_list(self, rows: list)-> list:
        pass
    
    ######################################################
    # Получение заголовка страницы Excel                 #
    # (если в качестве заголовка указано более 1 строки) #
    ######################################################
    def get_new_header(self, rows_list: list) -> list:
        if not rows_list:
            return
        rows_count = len(rows_list)
        columns_count = len(rows_list[0])
        matrix_cells = [ ["" if val is None else str(val).strip() for val in row]  for row in rows_list]
        # Т.к. при объединении ячеек в Excel значение 
        # оказывается в левом верхнем углу, то заполняем пустые ячейки
        # предыдущим значением в строке
        for r in range(rows_count):
            last_value = ''
            for c in range(columns_count):
                if matrix_cells[r][c] == '':
                    matrix_cells[r][c] = last_value
                else:
                    last_value = matrix_cells[r][c]
        # Объединяем ячейки по вертикали        
        all_columns_name = []
        for c in range(columns_count):
            column_name = []
            for r in range(rows_count):
                val = matrix_cells[r][c]
                if not column_name or column_name[-1] != val:
                    column_name.append(val)
            all_columns_name.append(' '.join(column_name).strip())
        return all_columns_name

    ######################################################
    # Установка заголовка                                #
    # (если в качестве заголовка указано более 1 строки) #
    ######################################################
    def set_new_header(self, rows: list):
        pass

    ###############################
    # Обработчик кнопки Применить #
    ###############################
    def on_apply_clicked(self):
        cur_idx = self.view.tabExcel.currentIndex()
        cur_sheet_name = self.view.tabExcel.tabText(cur_idx)
        cur_table = self.view.tabExcel.widget(cur_idx)
        cur_model = cur_table.model()
        # список list объектов QModelIndex
        selected_indexes = cur_table.selectionModel().selectedRows()
        selected_rows: list = sorted(list(set([idx.row() for idx in selected_indexes]))) 
        if not selected_rows:
            QMessageBox.warning(self.view, 'Предупреждение', 'Вы не выделили ни одной строки')
            return
        # Если выделено больше 1 строки, то предполагаем,
        # что имена колонок многоуровневые
        if len(selected_rows)>1:
            columns_count = cur_model.columnCount() if cur_model else cur_table.columnCount()
            rows_list = []
            for r in selected_rows:
                row_data = []
                for c in range(columns_count):
                    idx = cur_model.index(r,c)
                    val = cur_model.data(idx)
                    row_data.append(val)
                rows_list.append(row_data)
        
            # В первую выделенную строку перезаписываем 
            # отредактированные названия колонок
            header_row = selected_rows[0]
            columns_name_list = self.get_new_header(rows_list)
            df = cur_model._data
            for c, column_name in enumerate(columns_name_list):
                df.iat[header_row, c] = column_name
            # Удаляем оставшиеся строки
            for r in selected_rows[1:]:
                for c in range(columns_count):
                    df.iat[r, c] = ''
            cur_model.update_data(df)
        

        self._selected_rows_dict[cur_sheet_name] = selected_rows
        if len(selected_rows) > 1:
            msg = f"Лист '{cur_sheet_name}': сохранен диапазон строк {selected_rows[0]}-{selected_rows[-1]}."
        else:
            msg = f"Лист '{cur_sheet_name}': сохранена строка {selected_rows[0]}."
            
        self.view.ptxtInfo.setPlainText(msg)

    ########################
    # Обработчик кнопки OK #
    ########################
    def on_accept_clicked(self):
        pass

        
