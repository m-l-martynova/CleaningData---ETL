#from pathlib import Path
from typing import cast
from views import DialogLoaderView
from data_to_pandas import DataToPandas
from PySide6.QtWidgets import (QTableView, QPushButton, QWidget, QMessageBox, 
                               QPlainTextEdit, QTabWidget, QHeaderView, QFrame, QVBoxLayout)
from PySide6.QtCore import QModelIndex, Qt
from collections import defaultdict
from util_files import clear_df, CsvConfig, get_csv_file, ExcelConfig
from util_qt import set_equal_interactive_columns, set_model_to_table
import pandas as pd

#####################################
#####################################
## Контроллер загрузки файла Excel ##
#####################################
#####################################

class DialogLoaderController:
    def __init__(self, file_path: str, dialog_view: DialogLoaderView, parent_width: int, mode: str, excel_config: ExcelConfig | None, csv_config: CsvConfig | None = None):
        self.file_path = file_path
        self.view = dialog_view
        self.estimated_width = parent_width
        self.mode = mode # excel или csv
        # Строки, выделенные как заголовки
        self._selected_rows_dict = defaultdict(list)
        # Новые заголовки
        self._new_headers_dict: dict = defaultdict(list)
        # Текущий индекс вкладок с данными и информацией
        self._current_idx_tabs = 0
        # Словарь с информацией о Excel файле
        self.excel_config = excel_config
        # Словарь с информацией о CSV файле 
        self.csv_config = csv_config
                
        if self.csv_config is not None and self.mode == 'csv':
            self.txt_info_csv = (f'В файле количество строк = {self.csv_config.rows}, столбцов = {self.csv_config.cols}.\n'
                                f'Кодировка: {self.csv_config.encoding}, разделитель: {self.csv_config.separator}')


        # Связываем сигналы от вкладок
        self.view.tabData.currentChanged.connect(self._sync_tab_info)
        self.view.tabInfo.currentChanged.connect(self._sync_tab_data)

        # Обработчики кнопок
        self.view.btnApply.clicked.connect(self.on_apply_clicked)
        self.view.btnLoadSource.clicked.connect(self.on_load_source_clicked)
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)
    
    #######################
    # Имя текущей вкладки #
    #######################
    @property
    def _current_sheet_name(self) -> str:
        # Если вкладки еще не созданы, возвращаем пустую строку во избежание ошибок
        if self.view.tabData.count() == 0:
            return ""
        return self.view.tabData.tabText(self._current_idx_tabs)
    
    #####################################
    # Получить словарь с номерами строк,#
    # соответствующих заголовку         #
    #####################################
    #def get_selected_rows_dict(self):
     #   return self._selected_rows_dict
    

    #####################################
    # Получить словарь с заголовками    #
    #####################################
    #def get_new_headers_dict(self):
     #   return self._new_headers_dict

    #########################
    # Синхронизация вкладок #
    #########################
    def _sync_tab_info(self, index: int):
        self._current_idx_tabs = index
        # Блокируем сигналы второго таба, чтобы он не вызывал обратное переключение
        self.view.tabInfo.blockSignals(True)
        self.view.tabInfo.setCurrentIndex(index)
        self.view.tabInfo.blockSignals(False)
    def _sync_tab_data(self, index: int):
        self._current_idx_tabs = index
        # Блокируем сигналы первого таба, чтобы избежать рекурсии
        self.view.tabData.blockSignals(True)
        self.view.tabData.setCurrentIndex(index)
        self.view.tabData.blockSignals(False)

    ######################################
    # Получении информации о листе Excel #
    # (количество колонок, строк)        #
    ######################################
    def get_info_sheet_text(self, sheet_name: str) -> str | None:
        if self.excel_config is not None and self.excel_config.sheets_dict is not None:
            r, c = self.excel_config.sheets_dict[sheet_name]
            result = f'На исходном листе (до удаления полностью пустых строк и колонок): строк = {r}, колонок = {c}.'
        if self.csv_config is not None and self.mode == 'csv':
            result = self.txt_info_csv
        return result

    ##################################
    # Начальная загрузка файла Excel #
    ##################################
    def load_excel(self):
        try:
            # Определяем ширину для таблиц
            width_table = self.estimated_width - self.view.frRight.minimumWidth()
            self.view.tabData.clear() 
            self.view.tabInfo.clear()
            if self.excel_config is not None:
                nrows= self.excel_config.count_rows_preview 
                engine = self.excel_config.engine 
                sheets_list = list(self.excel_config.sheets_dict.keys())
            # Читаем файл Excel
            excel_sheets = pd.read_excel(self.file_path, sheets_list, engine=engine, nrows=nrows, header=None) # type: ignore
            for sheet_name, df in excel_sheets.items():
                # Вывод листов Excel на закладки
                df = clear_df(df)
                if df.empty:
                    continue
                cur_table = set_model_to_table(df, width_table)
                if cur_table is not None:
                    self.view.tabData.addTab(cur_table, str(sheet_name))
                    # Создание закладок для информации 
                    cur_ptxt_info = QPlainTextEdit()
                    cur_ptxt_info.setReadOnly(True)
                    cur_ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                    cur_ptxt_info.setPlainText(str(self.get_info_sheet_text(sheet_name)))
                    self.view.tabInfo.addTab(cur_ptxt_info, str(sheet_name))
            
            # Устанавливаем закладки на нулевые позиции
            self._current_idx_tabs = 0
            if self.view.tabData.count() > 0: 
                self.view.tabData.setCurrentIndex(0)
            if self.view.tabInfo.count() > 0: 
                self.view.tabInfo.setCurrentIndex(0)
        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка", f"При загрузке файла Excel произошла ошибка:\n {e}")

    ################################
    # Начальная загрузка файла CSV #
    ################################
    def load_csv(self, file_path):
        try:
            # Определяем ширину таблицы
            width_table = self.estimated_width - self.view.frRight.minimumWidth()
            self.view.tabData.clear()
            self.view.tabInfo.clear()

            if self.csv_config is not None:
                # Устанавливаем количество строк для предпросмотра
                result_load = get_csv_file(file_path, csv_config=self.csv_config, mode_previw=True)
            if result_load is None or result_load['df'] is None:
                return QMessageBox.critical(self.view, 'Ошибка', f'Не удалось загрузить файл для предпросмотра:\n{file_path}')
            df = result_load['df']
            df = clear_df(df)
            table = set_model_to_table(df, width_table)
            if table is not None and self.csv_config is not None:
                self.view.tabData.addTab(table, 'csv')
                # Создание закладки для информации 
                ptxt_info = QPlainTextEdit()
                ptxt_info.setReadOnly(True)
                ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                txt = self.txt_info_csv
                ptxt_info.setPlainText(txt)
                self.view.tabInfo.addTab(ptxt_info, 'Информация')
        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При загрузке файла CSV произошла ошибка:\n {e}')


    #####################################
    # Создание матрицы выделенных ячеек #
    #####################################
    def create_rows_list(self, model: DataToPandas, rows: list)-> list[list]:
        columns_count = model.columnCount()
        result_list = []
        for r in rows:
            row_data = []
            for c in range(columns_count):
                idx = model.index(r,c)
                val = model.data(idx)
                val = " ".join(str(val).split())
                row_data.append(val)
            result_list.append(row_data)
        return result_list
    
    ######################################################
    # Получение заголовка страницы Excel                 #
    # (если в качестве заголовка указано более 1 строки, # 
    # то производится объединение по вертикали           #
    ######################################################
    def get_new_header_list(self, rows_list: list) -> list | None:
        if not rows_list:
            return
        rows_count = len(rows_list)
        columns_count = len(rows_list[0])
        # Т.к. при объединении ячеек в Excel значение 
        # оказывается в левом верхнем углу, то заполняем пустые ячейки
        # предыдущим значением в первой выделенной строке
        last_value = ''
        for c in range(columns_count):
            if rows_list[0][c] == '':
                rows_list[0][c] = last_value
            else:
                last_value = rows_list[0][c]
        # Объединяем ячейки по вертикали        
        all_columns_name = []
        for c in range(columns_count):
            column_name = []
            for r in range(rows_count):
                val = rows_list[r][c]
                if not column_name or column_name[-1] != val:
                    column_name.append(val)
            all_columns_name.append(' '.join(column_name).strip())
        return all_columns_name

    ####################################################
    # Замена строки, соответствующей новому заголовку  #
    ####################################################
    def set_new_header_row(self, model: DataToPandas, selected_rows_: list, rows_list_: list):
        header_row = selected_rows_[0]
        columns_name_list = self.get_new_header_list(rows_list_)
        df = model._data
        columns_count = model.columnCount()
        if columns_name_list is not None:
            for c, column_name in enumerate(columns_name_list):
                df.iat[header_row, c] = column_name
                self._new_headers_dict[self._current_sheet_name].append(column_name)
            # Удаляем оставшиеся строки
            for r in selected_rows_[1:]:
                for c in range(columns_count):
                    df.iat[r, c] = ''
            model.update_data(df)
        else:
            QMessageBox.critical(self.view, 'Ошибка', 'Ошибка set_new_header: список заголовков пуст или не найден')

    ###############################
    # Обработчик кнопки Применить #
    ###############################
    def on_apply_clicked(self):
        # Проверяем, что заголовок еще не сформирован
        count_selected_rows = len(self._selected_rows_dict[self._current_sheet_name])
        if count_selected_rows > 0:
            QMessageBox.warning(self.view, 'Внимание', 'Строки для заголовка уже созданы.\nДля пересоздания загрузите исходный лист.')
            return
        
        cur_table = cast(QTableView, self.view.tabData.widget(self._current_idx_tabs))
        cur_model = cast(DataToPandas, cur_table.model())
        # специальный контейнер QModelIndexList 
        # (типа списка объектов QModelIndex)
        selected_indexes = cur_table.selectionModel().selectedRows()
        selected_rows: list = sorted(list(set([idx.row() for idx in selected_indexes]))) 
        if not selected_rows:
            QMessageBox.warning(self.view, 'Предупреждение', 'Вы не выделили ни одной строки')
            return
        # Формируем матрицу значений из выделенных строк
        rows_list = self.create_rows_list(cur_model, selected_rows)
        # В первую выделенную строку перезаписываем 
        # отредактированные названия колонок (если выделено 
        # более одной строки, то производится объединение по вертикали)
        self.set_new_header_row(cur_model, selected_rows, rows_list)
        
        self._selected_rows_dict[self._current_sheet_name] = selected_rows
        if len(selected_rows) > 1:
            info = (
                f"В качестве заголовка указан диапазон строк: "
                f"{selected_rows[0]}-{selected_rows[-1]}. Произведена корректировка заголовка.")
        else:
            info = f"В качестве заголовка указана строка {selected_rows[0]}."
            
        cur_ptxt_edit = cast(QPlainTextEdit, self.view.tabInfo.widget(self._current_idx_tabs))
        cur_ptxt_edit.setPlainText(f'{self.get_info_sheet_text(self._current_sheet_name)}\n{info}')

    #############################################
    # Обработчик кнопки                         #
    # Загрузить исходный вариант текущего листа #
    #############################################
    def on_load_source_clicked(self):
        # Очищаем список выделенных строк и заголовков
        self._selected_rows_dict[self._current_sheet_name] = []
        self._new_headers_dict[self._current_sheet_name] = []
        cur_ptxt_edit = cast(QPlainTextEdit, self.view.tabInfo.widget(self._current_idx_tabs))
        cur_ptxt_edit.setPlainText(str(self.get_info_sheet_text(self._current_sheet_name)))

        df = pd.read_excel(self.file_path, self._current_sheet_name, nrows=30, header=None)
        df = clear_df(df)
        cur_table = cast(QTableView, self.view.tabData.widget(self._current_idx_tabs))
        cur_model = cast(DataToPandas, cur_table.model())
        cur_model.update_data(df)

        
    ########################
    # Обработчик кнопки OK #
    ########################
    def on_ok_clicked(self):
        if self.mode == 'excel':
            # Проверяем что для всех листов Excel установлен заголовок, 
            # если заголовок не установлен, то берем нулевую строку
            for i in range(self.view.tabData.count()):
                sheet_name = self.view.tabData.tabText(i)
                cur_table = cast(QTableView, self.view.tabData.widget(i))
                cur_model = cast(DataToPandas, cur_table.model())
                if self._new_headers_dict.get(sheet_name) is None:
                    row_list = cur_model._data.iloc[0].tolist()
                    self._new_headers_dict[sheet_name] = row_list
                if self._selected_rows_dict.get(sheet_name) is None:
                    self._selected_rows_dict[sheet_name] = [0]
            # Передаем информацию о заголовках в excel_config
            if self.excel_config is not None and self._selected_rows_dict is not None:
                self.excel_config.rows_old_header = {sheet_name:  row_list for sheet_name, row_list in self._selected_rows_dict.items()}
                self.excel_config.new_header = {sheet_name:  col_name_list for sheet_name, col_name_list in self._new_headers_dict.items()}
        
        # Передаем информацию о заголовках в csv_config
        if self.mode == 'csv':
            if self.csv_config is not None and self._selected_rows_dict is not None:
                self.csv_config.rows_old_header = {sheet_name:  row_list for sheet_name, row_list in self._selected_rows_dict.items()}
                self.csv_config.new_header = {sheet_name:  col_name_list for sheet_name, col_name_list in self._new_headers_dict.items()}
        
        self.view.accept()

    ############################
    # Обработчик кнопки Cancel #
    ############################
    def on_cancel_clicked(self):
        self.view.reject()