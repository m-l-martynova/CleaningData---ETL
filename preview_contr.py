import pandas as pd
from typing import cast
from views import DialogPreviewView
from data_to_pandas import DataToPandas
from PySide6.QtWidgets import QTableView, QMessageBox, QPlainTextEdit, QFrame, QVBoxLayout, QCheckBox
from PySide6.QtCore import QItemSelectionModel
from collections import defaultdict
from util_data import clear_df, DataConfig, get_data, get_info_sheet_text
from util_qt import set_model_to_table, get_selected_cols, get_selected_rows, create_dialog_question
from util_common import get_str_nested_list, format_read_error

#####################################
#####################################
## Контроллер загрузки файла Excel ##
#####################################
#####################################

class DialogPreviewController:
    def __init__(self, dialog_view: DialogPreviewView, parent_width: int, data_config: DataConfig, count_rows: int | None):
        self.view = dialog_view
        self.estimated_width = parent_width
        self.data_config = data_config
        # Количество строк для предпросмотра
        self.count_rows : int | None = count_rows
        # Строки, выделенные как заголовки
        self._selected_rows_dict = defaultdict(list)
        # Новые заголовки
        self._new_headers_dict: dict = defaultdict(list)
        # Список колонок для загрузки (если пользователь выделил и удалил колонки)
        self._columns_load_dict: dict = defaultdict(list)
        # Текущий индекс вкладок с данными и информацией
        self._current_idx_tabs = 0
        self._count_cols_list: list[int] = []

        # Связываем сигналы от вкладок
        self.view.tabData.currentChanged.connect(self._sync_tab_info)
        self.view.tabInfo.currentChanged.connect(self._sync_tab_data)

        # Обработчики кнопок
        self.view.btnApply.clicked.connect(self.on_apply_clicked)
        self.view.btnLoadSource.clicked.connect(self.on_load_source_clicked)
        self.view.btnDelCols.clicked.connect(self.on_del_cols_clicked)
        self.view.btnInversionSelection.clicked.connect(self.on_inversion_selection_clicked)
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)

        # Обработчик комбобокса режима выбора
        self.view.cbSelectMode.currentIndexChanged.connect(self.on_cb_select_mode_changed)

    #######################
    # Имя текущей вкладки #
    #######################
    @property
    def _current_sheet_name(self) -> str:
        # Если вкладки еще не созданы, возвращаем пустую строку во избежание ошибок
        if self.view.tabData.count() == 0:
            return ""
        return self.view.tabData.tabText(self._current_idx_tabs)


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


    #######################################################
    # Получение текущего QPlainTextEdit с вкладки tabInfo #
    #######################################################
    def get_current_ptxt_edit(self, idx: int) -> QPlainTextEdit | None:
        current_frame = self.view.tabInfo.widget(idx)
        if current_frame is not None:
            ptxt_edit = current_frame.findChild(QPlainTextEdit)
            return ptxt_edit
        return None


    ##################################################
    # Получение текущего QCheckBox с вкладки tabInfo #
    ##################################################
    def get_current_chb(self, idx: int) -> QCheckBox | None:
        current_frame = self.view.tabInfo.widget(idx)
        if current_frame is not None:
            cur_chb = current_frame.findChild(QCheckBox)
            return cur_chb
        return None


    ############################
    # Начальная загрузка файла #
    ############################
    def load_data_preview(self):
        try:
            if self.data_config is None:
                return
            # Определяем ширину для таблиц
            width_table = self.estimated_width - self.view.frRight.minimumWidth()

            # Читаем файл
            all_data = get_data(self.data_config, self.count_rows)
            if all_data is None or not all_data.get('data') or all_data.get('data_config') is None:
                QMessageBox.critical(self.view, 'Ошибка', f'Не удалось загрузить данные для предпросмотра из файла:\n'
                                                          f'{self.data_config.file_path}')
                return
            bad_lines_list = all_data['bad_lines_list']
            # Получаем ОСНОВНЫЕ ДАННЫЕ ИЗ ФАЙЛА
            # (в виде словаря) имя листа: df
            data = all_data['data']
            self.data_config = all_data['data_config']

            # Выводим данные на закладки tabData и tabInfo
            for sheet_name, df in data.items():
                if df.empty:
                    continue
                cur_table = set_model_to_table(df, width_table)
                if cur_table is not None:
                    self.view.tabData.addTab(cur_table, str(sheet_name))
                    # Создание закладок для информации tabInfo (имя закладки обязательно sheet_name)
                    # на каждой закладке многострочный эдит и чекбокс Не загружать данный лист
                    cur_fr = QFrame()
                    cur_layout = QVBoxLayout(cur_fr)
                    cur_ptxt_info = QPlainTextEdit()
                    cur_ptxt_info.setReadOnly(True)
                    cur_ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                    cur_ptxt_info.setPlainText(str(get_info_sheet_text(self.data_config, sheet_name)))
                    cur_chb_not_load = QCheckBox()
                    cur_chb_not_load.setText('Не загружать данный лист')
                    cur_chb_not_load.setChecked(False)
                    cur_layout.addWidget(cur_ptxt_info)
                    cur_layout.addWidget(cur_chb_not_load)
                    self.view.tabInfo.addTab(cur_fr, str(sheet_name))
                # Формируем список с количеством загруженных колонок (для проверки возможности объединения)
                self._count_cols_list.append(df.shape[1])

            # Устанавливаем закладки на нулевые позиции
            self._current_idx_tabs = 0
            if self.view.tabData.count() > 0:
                self.view.tabData.setCurrentIndex(0)
            if self.view.tabInfo.count() > 0:
                self.view.tabInfo.setCurrentIndex(0)

            # Если Excel и закладок больше 1, разблокируем чекбоксы
            # Одинаковая структура листов и Объединять листы
            if self.data_config.file_type == 'CSV':
                self.view.chbSameStructure.setChecked(True)
            else:
                if self.view.tabData.count() > 1:
                    self.view.chbSameStructure.setEnabled(True)
                    self.view.chbConcat.setEnabled(True)

            # Если есть битые строки в файле CSV или ошибки
            # Если есть битые строки в файле CSV или ошибки
            if bad_lines_list:
                msg = get_str_nested_list(bad_lines_list)
                QMessageBox.warning(self.view, 'Предупреждение',
                                    f'При загрузке файла получены сообщения:\n{msg}')
        except Exception as e:
            msg = format_read_error(e, self.data_config.file_path, self.data_config.engine) # type: ignore
            QMessageBox.critical(self.view, "Ошибка", f"При загрузке файла произошла ошибка:\n {e}")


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

    #####################################
    # Создание матрицы выделенных ячеек #
    #####################################
    def _create_rows_list(self, model: DataToPandas, rows: list)-> list[list]:
        columns_list = model._data.columns.tolist()
        result_list = []
        for r in rows:
            row_data = []
            for col in columns_list:
                c = int(col)
                idx = model.index(r,c)
                val = model.data(idx)
                val = " ".join(str(val).split())
                row_data.append(val)
            result_list.append(row_data)
        return result_list


    ######################################################
    # Получение заголовка из текущей таблицы             #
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
        df = model._data.astype(object)
        #df = model._data
        columns_count = model.columnCount()
        if columns_name_list:
            for c, column_name in enumerate(columns_name_list):
                df.iat[header_row, c] = column_name
                self._new_headers_dict[self._current_sheet_name].append(column_name)
            # Удаляем оставшиеся строки
            for r in selected_rows_[1:]:
                for c in range(columns_count):
                    df.iat[r, c] = ''
            model.update_data(df)
        else:
            QMessageBox.critical(self.view, 'Ошибка', 'Ошибка set_new_header_row: список заголовков пуст или не найден')


    #########################################
    # Получаем конфиг из окна предпросмотра #
    #########################################
    def get_data_config(self) -> DataConfig:
        return self.data_config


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
        selected_rows: list | None = get_selected_rows(cur_table)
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

        cur_ptxt_edit: QPlainTextEdit | None = self.get_current_ptxt_edit(self._current_idx_tabs)
        if cur_ptxt_edit is not None:
            cur_ptxt_edit.appendPlainText(info)


    #############################################
    # Обработчик кнопки                         #
    # Загрузить исходный вариант текущего листа #
    #############################################
    def on_load_source_clicked(self):
        # Очищаем список выделенных строк, заголовков, колонок
        self._selected_rows_dict.pop(self._current_sheet_name, None)
        self._new_headers_dict.pop(self._current_sheet_name, None)
        self._columns_load_dict.pop(self._current_sheet_name, None)

        df = pd.read_excel(self.data_config.file_path, self._current_sheet_name, nrows=self.count_rows,
                           engine=self.data_config.engine, header=None) # type: ignore
        df = clear_df(df)
        cur_table = cast(QTableView, self.view.tabData.widget(self._current_idx_tabs))
        cur_model = cast(DataToPandas, cur_table.model())
        cur_model.update_data(df)

        cur_ptxt_edit: QPlainTextEdit | None = self.get_current_ptxt_edit(self._current_idx_tabs)
        if cur_ptxt_edit is not None:
            cur_ptxt_edit.setPlainText(str(get_info_sheet_text(self.data_config, self._current_sheet_name)))


    ##############################
    # Обработчик кнопки          #
    # Удалить выделенные колонки #
    ##############################
    def on_del_cols_clicked(self):
        cur_table = cast(QTableView, self.view.tabData.widget(self._current_idx_tabs))
        cur_model = cast(DataToPandas, cur_table.model())
        selected_cols = get_selected_cols(cur_table)
        if not selected_cols:
            QMessageBox.warning(self.view, 'Предупреждение', 'Вы не выделили ни одной колонки.')
            return
        if len(selected_cols) == cur_model.columnCount():
            QMessageBox.warning(self.view, 'Предупреждение', 'Должна остаться хотя бы одна колонка.')
            return
        # Удаляем выделенные колонки
        result_del = cur_model.remove_cols(selected_cols)
        if result_del:
            cur_ptxt_edit: QPlainTextEdit | None = self.get_current_ptxt_edit(self._current_idx_tabs)
            self._columns_load_dict[self._current_sheet_name] = cur_model.get_columns()
            if self._selected_rows_dict[self._current_sheet_name]:
                QMessageBox.warning(self.view, 'Предупреждение', 'После удаления колонок требуется указать заголовок снова.')
                # Очищаем список выделенных строк, заголовков
                self._selected_rows_dict[self._current_sheet_name] = []
                self._new_headers_dict[self._current_sheet_name] = []
                if cur_ptxt_edit is not None:
                    cur_ptxt_edit.setPlainText(str(get_info_sheet_text(self.data_config, self._current_sheet_name)))
            cols_str = ' '.join(str(idx) for idx in selected_cols)

            if cur_ptxt_edit is not None:
                cur_ptxt_edit.appendPlainText(f'Удалены колонки: {cols_str}')


    #####################
    # Обработчик кнопки #
    # Инверсия выбора   #
    #####################
    def on_inversion_selection_clicked(self):
        cur_table = cast(QTableView, self.view.tabData.widget(self._current_idx_tabs))
        cur_model = cast(DataToPandas, cur_table.model())
        selection_model = cur_table.selectionModel()
        col_count = cur_model.columnCount()

        selected_cols = get_selected_cols(cur_table)
        if not selected_cols:
            QMessageBox.warning(self.view, 'Предупреждение', 'Вы не выделили ни одной колонки.')
            return

        # Проходим по всем колонкам от 0 до последней
        for col in range(col_count):
            index = cur_model.index(0, col)
            # Toggle меняет состояние на противоположное, Columns применяет это ко всему столбцу
            selection_model.select(
                index,
                QItemSelectionModel.SelectionFlag.Toggle
                | QItemSelectionModel.SelectionFlag.Columns,
            )


    ########################
    # Обработчик кнопки OK #
    ########################
    def on_ok_clicked(self):
        # Проверяем чекбоксы Не загружать данный лист на закладках tabInfo
        # Формируем словарь листов, которые не будут загружены
        not_load_dict: dict[str, int] = {}
        for i in range(self.view.tabInfo.count()):
            cur_chb: QCheckBox | None = self.get_current_chb(i)
            if cur_chb is not None and cur_chb.isChecked():
                sheet_name = self.view.tabInfo.tabText(i)
                not_load_dict[sheet_name] = i

        if len(not_load_dict) == self.view.tabData.count():
            QMessageBox.critical(self.view, 'Ошибка', ('Нельзя удалить из импорта данных все листы.\n'
                                                        'Хотя бы для одного листа снимите галочку Не загружать данный лист.'))
            return

        # Если задано Одинаковая структура листов или Объединять листы
        # (чекбоксы доступны только если закладок больше 1 для Excel)
        if self.view.chbSameStructure.isChecked() or self.view.chbConcat.isChecked():
            # Делаем проверку, что изначальное количество колонок на загружаемых листах было одинаковым
            not_load_list = list(not_load_dict.values()) if not_load_dict else []
            warn_list = []
            source_cols_same = [c for _, c in self.data_config.sheets_dict.values() if isinstance(c, int)]
            if len(set(source_cols_same)) != 1:
                warn_list.append('Количество колонок в исходном файле на листах было различным.')
            load_cols_same = len(set(x for x in self._count_cols_list if x not in not_load_list))
            if load_cols_same != 1:
                warn_list.append('Количество колонок после очистки данных на листах было различным.')
            if warn_list:
                txt = '\n'.join(warn_list)
                msb = create_dialog_question(self.view, (f"{txt}\nВы уверены, что нужно продолжить?") )
                msb.setDefaultButton(QMessageBox.StandardButton.Cancel)
                reply = msb.exec()
                if  reply == QMessageBox.StandardButton.Cancel:
                    return

        # Удаляем из словарей листы, которые не надо загружать
        if not_load_dict:
            for sheet_name in not_load_dict:
                self.data_config.sheets_dict.pop(sheet_name, None)
                self.data_config.rows_old_headers.pop(sheet_name, None)
                self.data_config.new_headers.pop(sheet_name, None)
                self.data_config.columns_load.pop(sheet_name, None)

        # Если стоит галочка Не указанные заголовки таблиц принимать по нулевой строке
        if self.view.chbHeaderInZeroRow.isChecked():
            for i in range(self.view.tabData.count()):
                sheet_name = self.view.tabData.tabText(i)
                if sheet_name in self.data_config.sheets_dict:
                    cur_table = cast(QTableView, self.view.tabData.widget(i))
                    cur_model = cast(DataToPandas, cur_table.model())
                    if not self._new_headers_dict.get(sheet_name):
                        row_list = cur_model._data.iloc[0].tolist()
                        self._new_headers_dict[sheet_name] = row_list
                        self._selected_rows_dict[sheet_name] = [0]

        # Если стоят галочкм Одинаковая структура листов и Объединять листы
        if self.view.chbSameStructure.isChecked() or self.view.chbConcat.isChecked():
            sheet_name_min_idx = None
            # Если есть листы с удаленными колонками
            if self._columns_load_dict:
                # Определяем на какой закладке меньше всего колонок и по ней формируем словарь колонок
                count_cols_list = []
                for i in range(self.view.tabData.count()):
                    cur_table = cast(QTableView, self.view.tabData.widget(i))
                    cur_model = cast(DataToPandas, cur_table.model())
                    count_cols_list.append(cur_model.columnCount())
                min_idx = count_cols_list.index(min(count_cols_list))
                sheet_name_min_idx = self.view.tabData.tabText(min_idx)
                table_min_idx = cast(QTableView, self.view.tabData.widget(min_idx))
                model_min_idx = cast(DataToPandas, table_min_idx.model())
                self._columns_load_dict.clear()
                self._columns_load_dict[sheet_name_min_idx] = model_min_idx.get_columns()

            if not self.view.chbConcat.isChecked() and sheet_name_min_idx:
                # Если листы не объединяются, но у них одинаковая структура, и было удаление колонок
                # Задаем для всех листов одинаковые заголовки по листу, на котором меньше всего колонок
                rows_old_header = cast(list, self._selected_rows_dict.get(sheet_name_min_idx))
                new_header = cast(list, self._new_headers_dict.get(sheet_name_min_idx))
                for name in self.data_config.sheets_dict:
                    self._selected_rows_dict[name] = rows_old_header
                    self._new_headers_dict[name] = new_header

        self.data_config.same_structure = self.view.chbSameStructure.isChecked()
        self.data_config.concat = self.view.chbConcat.isChecked()

        self.data_config.columns_load = {sheet_name:  col_name_list for sheet_name, col_name_list in self._columns_load_dict.items()}
        self.data_config.rows_old_headers = {sheet_name:  row_list for sheet_name, row_list in self._selected_rows_dict.items()}
        self.data_config.new_headers = {sheet_name:  col_name_list for sheet_name, col_name_list in self._new_headers_dict.items()}

        self.view.accept()

    ############################
    # Обработчик кнопки Cancel #
    ############################
    def on_cancel_clicked(self):
        self.view.reject()


    ##############################
    # Обработчик комбобокса      #
    # Режим выбора               #
    ##############################
    def on_cb_select_mode_changed(self, index: int):
        cur_table = cast(QTableView, self.view.tabData.widget(self._current_idx_tabs))
        if cur_table is None:
            return
        cur_table.selectionModel().clear()
        if index == 0:
            self.view.btnDelCols.setEnabled(False)
            self.view.btnInversionSelection.setEnabled(False)
            cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
            cur_table.setSelectionMode(QTableView.SelectionMode.ExtendedSelection)
        else:
            self.view.btnDelCols.setEnabled(True)
            self.view.btnInversionSelection.setEnabled(True)
            cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectColumns)
            cur_table.setSelectionMode(QTableView.SelectionMode.MultiSelection)
