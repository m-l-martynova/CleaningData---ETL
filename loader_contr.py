import pandas as pd
from typing import cast
from views import DialogLoaderView
from cleaning_excel import ExcelToPandas
from PySide6.QtWidgets import (QTableView, QPushButton, QWidget, QMessageBox, 
                               QPlainTextEdit, QTabWidget, QHeaderView, QCheckBox, QFrame, QVBoxLayout)
from PySide6.QtCore import QModelIndex, Qt
from collections import defaultdict

class DialogLoaderController:
    def __init__(self, file_path: str, parent_width: int, dialog_view: DialogLoaderView):
        self.file_path = file_path
        self.view = dialog_view
        self._selected_rows_dict = defaultdict(list)
        self._current_idx_tabs = 0
        self.estimated_width = parent_width

        # Связываем сигналы от вкладок
        self.view.tabData.currentChanged.connect(self._sync_tab_info)
        self.view.tabInfo.currentChanged.connect(self._sync_tab_data)

        # Обработчики кнопок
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

    @property
    def _current_sheet_name(self) -> str:
        # Если вкладки еще не созданы, возвращаем пустую строку во избежание ошибок
        if self.view.tabData.count() == 0:
            return ""
        return self.view.tabData.tabText(self._current_idx_tabs)
    
    # Синхронизация вкладок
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

    # Получение текущего PlainTextEdit с вкладки tabInfo
    def get_current_ptxt_edit(self) -> QPlainTextEdit | None:
        current_frame = self.view.tabInfo.widget(self._current_idx_tabs)
        if current_frame is not None:
            ptxt_edit = current_frame.findChild(QPlainTextEdit)
            return ptxt_edit
        return None

    def setup_equal_interactive_columns(self, table: QTableView, col_count: int):
        header = table.horizontalHeader()
        # 1. Убираем авто-растяжение последней колонки
        header.setStretchLastSection(False)

        w = self.estimated_width - self.view.frRight.minimumWidth()
        w = (w - 100)//col_count
        if w < 85:
            w = 85

        # 3. СНАЧАЛА устанавливаем дефолтный размер для колонок
        header.setDefaultSectionSize(w)
    
        # 4. И только ПОСЛЕ этого включаем интерактивный режим для мыши!
        # Это принудительно отдаст контроль пользователю поверх установленного размера
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        


    ##################################
    # Начальная загрузка файла Excel #
    ##################################
    def load_excel(self):
        try:
            excel_sheets= pd.ExcelFile(self.file_path)
            if not excel_sheets.sheet_names:
                QMessageBox.warning(self.view, 'Внимание', 'Пустой файл.')
                return
            self.view.tabData.clear() 
            self.view.tabInfo.clear()
            for sheet_name in excel_sheets.sheet_names:
                # Вывод листов Excel на закладки
                df = excel_sheets.parse(sheet_name, nrows=30, header=None)
                df = df.dropna(how='all', axis=0)
                df = df.dropna(how='all', axis=1)
                df = df.reset_index(drop=True)
                df.columns = pd.RangeIndex(df.shape[1])
                
                cur_model = ExcelToPandas(df)
                cur_table = QTableView()
                cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
                cur_table.setModel(cur_model)
                cur_model.update_data(df)
                #cur_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

                self.setup_equal_interactive_columns(cur_table, df.shape[1])

                self.view.tabData.addTab(cur_table, str(sheet_name))

                # Создание закладок для информации 
                # и чекбоксов для установки нового заголовка
                cur_fr = QFrame()
                cur_layout = QVBoxLayout(cur_fr)
                cur_ptxt_info = QPlainTextEdit()
                cur_ptxt_info.setReadOnly(True)
                cur_ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                cur_chb_new_header = QCheckBox()
                cur_chb_new_header.setText('Использовать указанную строку (строки) как новый заголовок')
                cur_chb_new_header.setChecked(True)
                cur_layout.addWidget(cur_ptxt_info)
                cur_layout.addWidget(cur_chb_new_header)
                self.view.tabInfo.addTab(cur_fr, str(sheet_name))
            
            # Устанавливаем закладки на нулевые позиции
            self._current_idx_tabs = 0
            self.view.tabData.setCurrentIndex(0)
            self.view.tabInfo.setCurrentIndex(0)
        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка", f"При загрузке файла произошла ошибка:\n {e}")

    #####################################
    # Создание матрицы выделенных ячеек #
    #####################################
    def create_rows_list(self, model: ExcelToPandas, rows: list)-> list[list]:
        columns_count = model.columnCount()
        result_list = []
        for r in rows:
            row_data = []
            for c in range(columns_count):
                idx = model.index(r,c)
                val = model.data(idx)
                row_data.append(val)
            result_list.append(row_data)
        return result_list
    
    ######################################################
    # Получение заголовка страницы Excel                 #
    # (если в качестве заголовка указано более 1 строки) #
    ######################################################
    def get_new_header(self, rows_list: list) -> list | None:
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
    def set_new_header(self, model: ExcelToPandas, selected_rows_: list, rows_list_: list):
        header_row = selected_rows_[0]
        columns_name_list = self.get_new_header(rows_list_)
        df = model._data
        columns_count = model.columnCount()
        if columns_name_list is not None:
            for c, column_name in enumerate(columns_name_list):
                df.iat[header_row, c] = column_name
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
        cur_table = cast(QTableView, self.view.tabData.widget(self._current_idx_tabs))
        cur_model = cast(ExcelToPandas, cur_table.model())
        # специальный контейнер QModelIndexList 
        # (типа списка объектов QModelIndex)
        selected_indexes = cur_table.selectionModel().selectedRows()
        selected_rows: list = sorted(list(set([idx.row() for idx in selected_indexes]))) 
        if not selected_rows:
            QMessageBox.warning(self.view, 'Предупреждение', 'Вы не выделили ни одной строки')
            return
        # Если выделено больше 1 строки, то предполагаем,
        # что имена колонок многоуровневые
        if len(selected_rows)>1:
            rows_list = self.create_rows_list(cur_model, selected_rows)
            # В первую выделенную строку перезаписываем 
            # отредактированные названия колонок
            self.set_new_header(cur_model, selected_rows, rows_list)
        
        self._selected_rows_dict[self._current_sheet_name] = selected_rows
        if len(selected_rows) > 1:
            info = (
                f"Лист '{self._current_sheet_name}': в качестве заголовка указан диапазон строк "
                f"{selected_rows[0]}-{selected_rows[-1]}. Произведена корректировка заголовка")
        else:
            info = f"Лист '{self._current_sheet_name}': в качестве заголовка указана строка {selected_rows[0]}."
            
        cur_ptxt_edit = cast(QPlainTextEdit, self.get_current_ptxt_edit())
        cur_ptxt_edit.setPlainText(info)
        
    ########################
    # Обработчик кнопки OK #
    ########################
    def on_accept_clicked(self):
        pass

        
