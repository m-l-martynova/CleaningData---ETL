import pandas as pd
from collections import defaultdict
from views import DialogEditRow
from PySide6.QtCore import QModelIndex, QPersistentModelIndex, Qt, QObject, Slot
from PySide6.QtWidgets import QLabel, QVBoxLayout, QMessageBox
from PySide6.QtGui import QStandardItemModel, QStandardItem, QUndoStack
from custom_widgets import LineEditDropReplace
from util_qt import clear_layout, create_dialog_question
from util_common import all_values_non_empty
from undo_redo import UndoRedoEditRow

####################################
# Контроллер редактирования строк  #
# (из таблицы или битых строк CSV) #
####################################
class DialogEditRowController(QObject):
    def __init__(self, dialog_view: DialogEditRow, row_index: QModelIndex, parent=None,
                 sep: str | None = None, bad_lines: list [list] | None = None, mode: str = 'edit_row',
                 undo_stack: QUndoStack | None = None, may_be_empty: bool = True):
        super().__init__(parent)
        self.view = dialog_view
        # edit_row - для редактирования строки в таблице, bad_lines - для редактирования битых строк
        self.mode: str = mode
        # Сохраняем постоянный индекс строки (не сломается, если таблица обновится)
        self.row_index: QPersistentModelIndex = QPersistentModelIndex(row_index)
        # Стек отмены
        self.undo_stack = undo_stack
        # Разделитель для CSV строк из bad_lines_list
        self.sep: str | None = sep
        self.bad_lines_list: list [list] | None = bad_lines
        # Могут быть пустые поля (на будущее)
        self.may_be_empty: bool = may_be_empty

        # Модель для данных листвью
        self.lstv_model = QStandardItemModel()
        # Присваиваем в кастомный ListViewTextDrag данные из строки
        self.view.lstvSourceData.setModel(self.lstv_model)
        # Словарь номер колонки: кастомный эдит
        self.columns_edits_dict: dict[int, LineEditDropReplace] = {}
        # Список с исходными значениями ячеек строки
        self.source_data_list: list = []
        # Текущий индекс битой строки
        self.idx_bad_line: int = 0
        # Отредактированные строки в виде словаря
        # номер строки: {номер колонки: значение}
        self.fixed_lines_dict: dict[int, dict[int, str]] = {}
        # Словарь с индексами для последней сохраненной битой строки (для кнопки Применить шаблон)
        # номер колонки (номер эдита): список исходных индексов из self.source_data_list
        self.source_idx_dict: defaultdict[int, list[int]] = defaultdict(list)

        if self.mode == 'edit_row':
            self.view.frBadLine.setVisible(False)
            self.view.btnApplyTemplate.setVisible(False)
            self.view.btnRecordTemplate.setVisible(False)
            self.view.btnClearAll.setVisible(False)
        else:
            if self.bad_lines_list:
                self.view.lbBadLineCaption.setText(f'Строка 1 из {len(self.bad_lines_list)}:')
                if self.bad_lines_list is not None and len(self.bad_lines_list) > 1:
                    self.view.btnNext.setEnabled(True)
                self.view.ptxtCaptionRight.appendPlainText('Для заполнения данных по шаблону нажмите кнопку «Начать запись шаблона». '
                                                           'Перетащите из списка слева значения для колонок. '
                                                           'Нажмите «Остановить запись шаблона», далее  «Применить шаблон». '
                                                           'Корректное заполнение по шаблону возможно только, '
                                                           'если структура загруженных битых строк одинаковая.')
                self.fixed_lines_dict = {i: {} for i in range(len(self.bad_lines_list))}

        # Обработчики кнопок
        self.view.btnLoadSource.clicked.connect(self.on_load_source_clicked)
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)
        self.view.btnClearEdits.clicked.connect(self.on_clear_edits_clicked)
        self.view.btnClearAll.clicked.connect(self.on_clear_all_clicked)
        self.view.btnNext.clicked.connect(self.on_next_clicked)
        self.view.btnPrevious.clicked.connect(self.on_previous_clicked)
        self.view.btnApplyTemplate.clicked.connect(self.on_apply_template_clicked)
        self.view.btnRecordTemplate.toggled.connect(self.on_record_template_toggled)



    ##############################################
    # Заполняем данные для режима редактирования #
    ##############################################
    def fill_data_row(self):
        if not self.row_index.isValid():
            return
        self.columns_edits_dict.clear()
        self.source_data_list.clear()
        clear_layout(self.view.LayoutRight)

        # Номер строки
        row = self.row_index.row()
        # Модель (данные) строки
        model_row = self.row_index.model()
        layout: QVBoxLayout = self.view.LayoutRight

        for col in range(model_row.columnCount()):
            cell_index = model_row.index(row, col)
            if self.mode == 'edit_row':
                value = str(model_row.data(cell_index, Qt.ItemDataRole.DisplayRole) or "")
            header = model_row.headerData(col, Qt.Orientation.Horizontal, Qt.ItemDataRole.DisplayRole)
            # Если над колонкой есть нормальный заголовок, то записываем значение в эдит,
            # если нет, то в листвью (пока убрала)
            #has_header: bool = header is not None and str(header).strip() != "" and str(header) != str(col)
            label = QLabel(str(header))
            layout.addWidget(label)
            edit_idx = col if self.mode == 'bad_lines' else None
            line_edit = LineEditDropReplace(append_text=True, edit_idx=edit_idx)
            line_edit.idx_signal.connect(self.on_accept_idx_edit)
            layout.addWidget(line_edit)
            if self.mode == 'edit_row':
                line_edit.setText(value)
            self.columns_edits_dict[col] = line_edit
            if self.mode == 'edit_row' and value:
                item = QStandardItem(value)
                item.setEditable(False)
                self.source_data_list.append(item)
        if self.mode == 'bad_lines':
            self.fill_bad_line(0)
        # Загружаем клоны в модель через метод Загрузить в список первоначальный вариант
        if self.mode == 'edit_row':
            self.on_load_source_clicked()


    #############################################################
    # Сохраняем значения из полей обратно в ту же строку модели #
    #############################################################
    def save_row_changes(self):
        if self.mode == 'edit_row' and self.row_index is not None:
            if not self.row_index.isValid():
                return
            model_row = self.row_index.model()
            row = self.row_index.row()
            # Запоминаем старые значения всей строки до изменения
            old_values = [
                model_row.data(model_row.index(row, col), Qt.ItemDataRole.EditRole)
                for col in range(model_row.columnCount())
            ]
            # Формируем список новых значений
            new_values = list(old_values)
            for col, line_edit in self.columns_edits_dict.items():
                new_values[col] = line_edit.text()
            # Если ничего не поменялось — не засоряем историю отмены
            if old_values != new_values:
                if self.undo_stack is not None:
                    cmd = UndoRedoEditRow(model_row, row, old_values, new_values)
                    self.undo_stack.push(cmd)
                else:
                    for col, line_edit in self.columns_edits_dict.items():
                        idx = model_row.index(row, col)
                        model_row.setData(idx, line_edit.text(), Qt.ItemDataRole.EditRole)



    ###########################################################################
    # Выводим данные из словаря с откорректированными строками, если они есть #
    ###########################################################################
    def fill_corrected_line(self, i):
        row_dict = self.fixed_lines_dict.get(i)
        if row_dict:
            for col, edit_value in row_dict.items():
                self.columns_edits_dict[col].setText(edit_value)
        else:
            self.clear_edit_widgets()


    #################################
    # Заполняем данные битой строки #
    #################################
    def fill_bad_line(self, i: int):
        if self.bad_lines_list and 0 <= i < len(self.bad_lines_list):
            row_list: list = self.bad_lines_list[i]
            if row_list and self.sep:
                self.view.leBadLine.setText(self.sep.join(row_list))
                self.view.lbBadLineCaption.setText(f'Строка {i+1} из {len(self.bad_lines_list)}')
                # Заполняем список для листвью
                self.source_data_list.clear()
                for source_idx, value in enumerate(row_list):
                    item = QStandardItem(value)
                    item.setEditable(False)
                    # Сохраняем индекс в исходном списке строки (для кнопки Применить )
                    item.setData(source_idx, Qt.ItemDataRole.UserRole)
                    self.source_data_list.append(item)
                self.on_load_source_clicked()
                # Выводим данные из словаря с откорректированными строками, если они есть
                self.fill_corrected_line(i)


    ######################################
    # Получаем исправленные битые строки #
    ######################################
    def get_fixed_data(self) -> dict | None:
        if not self.bad_lines_list:
            return None

        fixed_only = {idx: row for idx, row in self.fixed_lines_dict.items() if row}
        not_fixed_list: list = []
        for idx, nested in self.fixed_lines_dict.items():
            if not nested:
                not_fixed_list.append(self.bad_lines_list[idx])

        # Формируем словарь по типу результата функции util_data.cleaning_html_text
        df = pd.DataFrame.from_dict(fixed_only, orient='index')
        # Если какие то строки не исправлены, значит они не нужны
        return {'data': df, 'bad_lines_list': not_fixed_list}


    ######################################
    # Сохранение данных для битой строки #
    ######################################
    def save_changes_bad_line(self):
        values = {
                  col: edit.text().strip()
                  for col, edit in self.columns_edits_dict.items()
                 }
        if not any(values.values()):
            self.fixed_lines_dict[self.idx_bad_line] = {}
            return
        self.fixed_lines_dict[self.idx_bad_line] = values


    ############################################
    # Проверяем готовность строки к сохранению #
    ############################################
    def is_row_ready(self, row_dict: dict[int, str]) -> bool:
        if not row_dict:
            return False
        if self.may_be_empty:
            return any(row_dict.values())
        return (
            len(row_dict) == len(self.columns_edits_dict)
            and all(row_dict.get(col, "") for col in self.columns_edits_dict)
        )


    ###############################
    # Обработка сигнала от едитов #
    ###############################
    @Slot(int, int)
    def on_accept_idx_edit(self, edit_idx: int, source_idx: int):
        if self.view.btnRecordTemplate.isChecked():
            self.source_idx_dict[edit_idx].append(source_idx)


    ###############################################################
    # Обработчик кнопки Загрузить в список первоначальный вариант #
    ###############################################################
    def on_load_source_clicked(self):
        self.lstv_model.clear()
        if self.source_data_list:
            self.lstv_model.appendColumn([item.clone() for item in self.source_data_list])


    #########################################
    # Обработчик кнопки Очистить поля ввода #
    #########################################
    def clear_edit_widgets(self):
        for edit in self.columns_edits_dict.values():
            edit.setText('')
    def on_clear_edits_clicked(self):
        if self.view.btnRecordTemplate.isChecked():
            self.source_idx_dict.clear()
        self.clear_edit_widgets()


    ##################################
    # Обработчик кнопки Очистить все #
    ##################################
    def on_clear_all_clicked(self):
        msd = create_dialog_question(self.view, 'Будут удалены все исправленные строки и шаблон (если он записывался).\n'
                                     'Продолжить?')
        msd.setDefaultButton(QMessageBox.StandardButton.Cancel)
        if msd.exec() == QMessageBox.StandardButton.Cancel:
            return
        self.view.btnRecordTemplate.setChecked(False)
        self.source_idx_dict.clear()
        self.clear_edit_widgets()
        for nested in self.fixed_lines_dict.values():
            nested.clear()


    ########################
    # Обработчик кнопки >> #
    ########################
    def on_next_clicked(self):
        self.view.btnRecordTemplate.setChecked(False)
        if self.bad_lines_list:
            self.save_changes_bad_line()
            self.idx_bad_line = self.idx_bad_line + 1
            self.fill_bad_line(self.idx_bad_line)
            if  0 < self.idx_bad_line <= len(self.bad_lines_list)-1:
                self.view.btnPrevious.setEnabled(True)
            if self.idx_bad_line == len(self.bad_lines_list)-1:
                self.view.btnNext.setEnabled(False)


    ########################
    # Обработчик кнопки << #
    ########################
    def on_previous_clicked(self):
        self.view.btnRecordTemplate.setChecked(False)
        if self.bad_lines_list:
            self.save_changes_bad_line()
            self.idx_bad_line = self.idx_bad_line -1
            self.fill_bad_line(self.idx_bad_line)
            if self.idx_bad_line == 0:
                self.view.btnPrevious.setEnabled(False)
            if 0 <= self.idx_bad_line < len(self.bad_lines_list):
                self.view.btnNext.setEnabled(True)


    ######################################
    # Обработчик кнопки Применить шаблон #
    ######################################
    def on_apply_template_clicked(self):
        self.view.btnRecordTemplate.setChecked(False)
        self.save_changes_bad_line()
        has_template = any(self.source_idx_dict.values())
        if self.mode != 'bad_lines' or not has_template:
            QMessageBox.critical(self.view, 'Ошибка', 'Шаблон не создан.')
            return
        if all_values_non_empty(self.fixed_lines_dict, dict):
            QMessageBox.information(self.view, 'Сообщение', 'Все строки уже исправлены.')
            return
        if self.bad_lines_list is not None:
            for row_idx, nested_dict in self.fixed_lines_dict.items():
                if len(nested_dict) == 0:
                    row_list = self.bad_lines_list[row_idx]
                    for col_idx in self.columns_edits_dict:
                        source_idx_list = self.source_idx_dict.get(col_idx, None)
                        if source_idx_list is not None:
                            value = ' '.join(str(row_list[i]) for i in source_idx_list if 0<=i<len(row_list))
                        else:
                            value = ''
                        nested_dict[col_idx] = value
                    self.fixed_lines_dict[row_idx] = nested_dict
        self.fill_corrected_line(self.idx_bad_line)


    ####################################
    # Обработчик кнопки Запись шаблона #
    ####################################
    def on_record_template_toggled(self, checked: bool):
        if checked:
            self.source_idx_dict.clear()
            self.view.btnRecordTemplate.setText('Остановить запись шаблона')
        else:
            self.view.btnRecordTemplate.setText('Начать запись шаблона')


    ########################
    # Обработчик кнопки OK #
    ########################
    def on_ok_clicked(self):
        if self.mode == 'edit_row':
            self.save_row_changes()
        if self.mode == 'bad_lines':
            self.save_changes_bad_line()
            if not self.may_be_empty:
                for idx_bad_line, row_dict in self.fixed_lines_dict.items():
                    if row_dict and not self.is_row_ready(row_dict):
                        QMessageBox.critical(self.view, 'Ошибка', f'Строка {idx_bad_line+1} заполнена не до конца. '
                                                                  f'Строки должны быть заполнены полностью или пустыми.')
                        return
            has_fixed = any(self.fixed_lines_dict.values())
            if not has_fixed:
                QMessageBox.warning(self.view, 'Предупреждение', 'Не исправлено ни одной строки.\nДля выхода без сохранения нажмите Отмена.')
                return
        self.view.accept()


    ############################
    # Обработчик кнопки Cancel #
    ############################
    def on_cancel_clicked(self):
        self.view.reject()
