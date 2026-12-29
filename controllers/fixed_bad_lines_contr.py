from typing import cast
from collections import defaultdict

import pandas as pd
from PySide6.QtCore import Qt, QObject
from PySide6.QtWidgets import QTableView, QDialog, QMessageBox, QRadioButton

from core.views import DialogFixedBadLinesView, DialogEditRow
from core.data_to_pandas import DataToPandas
from controllers.edit_row_contr import DialogEditRowController
from core.util_data import create_rows_list
from core.util_qt import (customize_window_size, set_equal_interactive_columns, create_dialog_question, clear_table,
                     calc_height_dialog,
                     )
from core.configs import DataConfig


# region Контроллер редактора битых строк
# =======================================

class DialogFixedBadLinesController(QObject):
    def __init__(self, dialog_view: DialogFixedBadLinesView, parent_width: int,
                 data_config: DataConfig,
                 bad_lines_list: list[list],
                 source_data: dict,
                 parent=None):
        super().__init__(parent)
        self.view = dialog_view
        self.estimated_width = parent_width
        self.data_config = data_config
        # Исходный список битых строк (до очистки)
        self.bad_lines_list: list[list] = bad_lines_list
        # Исходные данные после очистки
        self.source_data = source_data
        # Список не исправленных битых строк
        self.new_bad_lines_list: list[list] | None = None
        # Данные в таблице исправленных строк
        self.source_df: pd.DataFrame | None = None
        # Словарь групп исходных или не исправленных строк
        # {количество колонок: список индексов строк}
        self.group_dict: dict [int, list[int]] = defaultdict(list)

        # Обработчики кнопок
        self.view.rbtnGroup.buttonClicked.connect(self.on_rb_toggled)
        self.view.chbGroup.toggled.connect(self.on_chb_group_toggled)
        self.view.btnEdit.clicked.connect(self.on_additional_clicked)
        self.view.btnLoadSource.clicked.connect(self.on_load_source_clicked)
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)

# endregion

    # region I/O

    # Устанавливаем начальное состояние для данных
    def set_source_data(self):
        self.new_bad_lines_list: list[list] | None = self.source_data.get('bad_lines_list')
        self.source_df: pd.DataFrame | None = self.source_data.get('data')


    # Выводим исправленные битые строки
    # =================================
    def show_data (self):
        count_bad_lines = len(self.bad_lines_list)
        self.set_source_data()
        count_row_fixed = self.source_df.shape[0] if self.source_df is not None else 0
        if self.source_df is None or self.source_df.empty:
            header_list = self.data_config.new_headers.get(self.data_config.file_name)
            if header_list:
                self.source_df = pd.DataFrame(columns=header_list)
        if self.source_df is not None:
            width_table = self.estimated_width - self.view.frInfo.minimumWidth()
            cur_model = DataToPandas(self.source_df)
            cur_table = cast(QTableView, self.view.tFixedData)
            cur_table.setModel(cur_model)
            cur_model.update_data(self.source_df)
            # Настройка отображения колонок (равные столбцы)
            set_equal_interactive_columns(cur_table, self.source_df.shape[1], width_table)
            cur_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")

            self.view.ptxtInfo.appendPlainText(f'Всего битых строк: {count_bad_lines}.\n'
                                            f'Автоматически успешно исправлено: {count_row_fixed}.\n'
                                            f'Не удалось автоматически исправить: {len(self.new_bad_lines_list) if self.new_bad_lines_list else 0}')

    # Получаем подтвержденный результат
    # =================================
    def get_fixed_data(self) -> pd.DataFrame | None:
        cur_table = cast(QTableView, self.view.tFixedData)
        cur_model = cast(DataToPandas, cur_table.model())
        return cur_model._data if cur_model is not None else None

    # Заполняем комбобокс с группами строк одинаковой длины
    # =====================================================
    def fill_cb_group(self, bad_lines: list | None):
        self.group_dict.clear()
        self.view.cbGroup.clear()
        if not bad_lines:
            return
        for i in range(len(bad_lines)):
            count_cols = len(bad_lines[i])
            self.group_dict[count_cols].append(i)
        for i, key in enumerate(self.group_dict.keys()):
            text = f'Группа кол-во колонок ({str(key)}) содержит {len(self.group_dict[key])} стр.'
            self.view.cbGroup.addItem(text)
            self.view.cbGroup.setItemData(i, self.group_dict[key])

    # endregion

    # region Кнопки
    # =============

    # Радио-кнопки
    # ============
    def on_rb_toggled(self):
        if self.view.rbEditNotFixed.isChecked() and self.new_bad_lines_list:
            self.view.chbGroup.setEnabled(True)
            self.fill_cb_group(self.new_bad_lines_list)
        else:
            self.view.chbGroup.setChecked(False)
            self.view.chbGroup.setEnabled(False)
            self.view.cbGroup.setEnabled(False)
            self.view.cbGroup.clear()

    # Чекбокс Загружать группами по количеству колонок
    # ================================================
    def on_chb_group_toggled(self, checked: bool):
        self.view.cbGroup.setEnabled(checked)

    # Кнопка Редактирование
    # =====================
    def on_additional_clicked(self):
        rbtn = cast(QRadioButton, self.view.rbtnGroup.checkedButton())
        if not self.new_bad_lines_list and self.view.rbEditNotFixed.isChecked():
            QMessageBox.information(self.view, 'Сообщение', 'Все битые строки исправлены.\n'
                                                            'При необходимости выберите другой режим.')
            return
        if self.view.rbEditSource.isChecked() or self.view.rbEditFixed.isChecked():
            text = 'исправленные строки будут потеряны' if self.view.rbEditSource.isChecked() else 'исправленные строки могут быть потеряны'
            msd = create_dialog_question(self.view, f'При переходе в режим редактирования «{rbtn.text()}»\n'
                                                        f'{text}.\n'
                                                        f'Продолжить?')
            msd.setDefaultButton(QMessageBox.StandardButton.Cancel)
            if msd.exec() == QMessageBox.StandardButton.Cancel:
                return

        if self.view.tFixedData is not None:
            cur_model = cast(DataToPandas, self.view.tFixedData.model())
            mode = 'bad_lines'
            title_dialog = f'Редактирование - режим «{rbtn.text()}»'
            # Определяем какой список битых строк передавать
            bad_lines: list[list[str]] | None = []
            if self.view.rbEditNotFixed.isChecked():
                if self.view.chbGroup.isChecked() and self.view.cbGroup.count()>0 and self.new_bad_lines_list:
                    idx_lines = self.view.cbGroup.currentData()
                    bad_lines = [self.new_bad_lines_list[i] for i in idx_lines]
                    title_dialog = f'{title_dialog} ({self.view.cbGroup.currentText()})'
                else:
                    bad_lines = self.new_bad_lines_list
            elif self.view.rbEditSource.isChecked():
                bad_lines = self.bad_lines_list
            elif self.view.rbEditFixed.isChecked():
                all_rows: list[int] = list(range(cur_model.rowCount()))
                bad_lines = [nested for nested in create_rows_list(cur_model, all_rows)]
            else:
                mode = 'edit_row'

            current_index = self.view.tFixedData.currentIndex()

            if self.view.rbEditRow.isChecked() and not current_index.isValid():
                QMessageBox.warning(self.view, 'Предупреждение', 'Выделите строку для редактирования.')
                return

            dialog_edit_row = DialogEditRow(parent=self.view)
            dialog_edit_row.setWindowTitle(title_dialog)
            dialog_edit_row_contr = DialogEditRowController(
                                        dialog_edit_row,
                                        row_index=current_index,
                                        header=self.view.tFixedData.horizontalHeader(),
                                        parent = dialog_edit_row,
                                        sep = self.data_config.csv_separator,
                                        bad_lines = bad_lines,
                                        mode = mode,
                                        edit_group=self.view.chbGroup.isChecked()
                                        )
            dialog_edit_row_contr.fill_data_row()
            percent_height = calc_height_dialog(self.view, cur_model.columnCount(), fix_height=300)
            customize_window_size(self.view, dialog_edit_row, percent_width=95, percent_height=percent_height)
            if dialog_edit_row.exec() == QDialog.DialogCode.Accepted:
                if not self.view.rbEditRow.isChecked():
                    new_header_list = self.data_config.new_headers.get(self.data_config.file_name)
                    # Получаем исправленные в ручном режиме строки (при редактировании списков bad_lines)
                    bad_lines_fixed: dict | None = dialog_edit_row_contr.get_fixed_data()
                    if bad_lines_fixed and isinstance(bad_lines_fixed.get('data'), pd.DataFrame):
                        # Исправленные строки
                        df_fixed: pd.DataFrame = bad_lines_fixed['data']
                        # Список не исправленных в диалоге строк
                        not_fixed_list: list | None = bad_lines_fixed['bad_lines_list']
                        # Переопределяем список не исправленных строк (кроме редактирования группы)
                        if not self.view.chbGroup.isChecked():
                            # Переписываем
                            if not self.view.rbEditFixed.isChecked():
                                self.new_bad_lines_list = not_fixed_list if not_fixed_list else None
                            # Дополняем для режима Исправленные строки
                            elif self.view.rbEditFixed.isChecked() and not_fixed_list:
                                self.new_bad_lines_list = (
                                                           self.new_bad_lines_list+not_fixed_list
                                                           if self.new_bad_lines_list
                                                           else not_fixed_list
                                                           )

                            not_fixed_count = len(self.new_bad_lines_list) if self.new_bad_lines_list else 0

                        if new_header_list:
                            df_fixed.columns = new_header_list

                        # Режим Не исправленные строки
                        if self.view.rbEditNotFixed.isChecked():
                            # Редактирование группы
                            if self.view.chbGroup.isChecked() and idx_lines:
                                self.new_bad_lines_list = ([self.new_bad_lines_list[i]
                                                           for i in range(len(self.new_bad_lines_list)) if i not in idx_lines]
                                                           if self.new_bad_lines_list else None)
                                not_fixed_count = len(self.new_bad_lines_list) if self.new_bad_lines_list else 0
                                group_text = f'{self.view.cbGroup.currentText()}, '
                            else:
                                group_text=''
                            df = self.source_df if self.source_df is not None else pd.DataFrame()
                            # Объединяем строки в таблице и исправленные вручную
                            df: pd.DataFrame = pd.concat([df, df_fixed], ignore_index=True)
                            self.source_df = df
                            cur_model.update_data(df)
                            self.view.ptxtInfo.appendPlainText(
                                                                f'Выбран режим «{rbtn.text()}», {group_text}'
                                                                f'исправлено строк: {df_fixed.shape[0]}, '
                                                                f'осталось не исправленных строк: {not_fixed_count}.'
                                                            )
                        # Режим Все загруженные битые строки или Исправленные строки
                        if self.view.rbEditSource.isChecked() or self.view.rbEditFixed.isChecked():
                            del_text = 'ранее исправленные строки удалены, ' if cur_model.rowCount() > 0 else ''
                            self.source_df = df_fixed
                            cur_model.update_data(df_fixed)
                            self.view.ptxtInfo.appendPlainText(
                                                                f'Выбран режим «{rbtn.text()}», '
                                                                f'{del_text}'
                                                                f'исправлено строк: {df_fixed.shape[0]}, '
                                                                f'осталось не исправленных строк: {not_fixed_count}.'
                                                            )
                    if self.view.rbEditNotFixed.isChecked():
                        self.fill_cb_group(self.new_bad_lines_list)
                else:
                    model_row = current_index.model()
                    row = current_index.row()
                    for col, line_edit in dialog_edit_row_contr.columns_edits_dict.items():
                        idx = model_row.index(row, col)
                        model_row.setData(idx, line_edit.text(), Qt.ItemDataRole.EditRole)

                    self.view.ptxtInfo.appendPlainText(f'Выполнено ручное редактирование строки {row}.')

    # Кнопка Загрузить исходный вариант
    # =================================
    def on_load_source_clicked(self):
        msd = create_dialog_question(self.view, 'При загрузке исходного варианта все исправления будут утеряны.\n'
                                                'Все равно продолжить?')
        msd.setDefaultButton(QMessageBox.StandardButton.Cancel)
        if msd.exec() == QMessageBox.StandardButton.Cancel:
            return
        clear_table(self.view.tFixedData)
        self.view.ptxtInfo.setPlainText('Произведена загрузка исходного варианта.')
        self.show_data()

    # Кнопка OK
    # =========
    def on_ok_clicked(self):
        self.view.accept()

    # Кнопка Cancel
    # =============
    def on_cancel_clicked(self):
        self.view.reject()

    # endregion
