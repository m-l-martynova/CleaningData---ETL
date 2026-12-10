import pandas as pd
from typing import cast
from views import DialogFixedBadLinesView
from PySide6.QtCore import QObject
from PySide6.QtWidgets import QTableView, QDialog, QMessageBox, QRadioButton
from data_to_pandas import DataToPandas
from views import DialogEditRow
from edit_row_contr import DialogEditRowController
from util_data import create_rows_list
from util_qt import customize_window_size, set_equal_interactive_columns, create_dialog_question
from configs import DataConfig


###############################################################
# Контроллер просмотра результатов редактирования битых строк #
###############################################################
class DialogFixedBadLinesController(QObject):
    def __init__(self, dialog_view: DialogFixedBadLinesView, parent_width: int,
                 data_config: DataConfig, df: pd.DataFrame,
                 bad_lines_list: list[list], new_bad_lines_list: list[list] | None,
                 parent=None):
        super().__init__(parent)
        self.view = dialog_view
        self.estimated_width = parent_width
        self.data_config = data_config
        # Исходный список битых строк
        self.bad_lines_list: list[list] = bad_lines_list
        # Список не исправленных битых строк
        self.new_bad_lines_list: list[list] | None = new_bad_lines_list
        self.source_df: pd.DataFrame = df

        # Обработчики кнопок
        self.view.btnEdit.clicked.connect(self.on_additional_clicked)
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)


    #####################################
    # Выводим исправленные битые строки #
    #####################################
    def show_data (self, count_bad_lines: int):
        # Определяем ширину для таблиц
        width_table = self.estimated_width - self.view.frInfo.minimumWidth()
        cur_model = DataToPandas(self.source_df)
        cur_table = cast(QTableView, self.view.tFixedData)
        cur_table.setModel(cur_model)
        cur_model.update_data(self.source_df)
        # Настройка отображения колонок (равные столбцы)
        set_equal_interactive_columns(cur_table, self.source_df.shape[1], width_table)
        cur_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")

        self.view.ptxtInfo.setPlainText(f'Всего битых строк: {count_bad_lines}.\n'
                                        f'Автоматически успешно исправлено: {cur_model.rowCount()}.\n'
                                        f'Не удалось автоматически исправить: {len(self.new_bad_lines_list) if self.new_bad_lines_list else 0}')


    #####################################
    # Получаем подтвержденный результат #
    #####################################
    def get_fixed_data(self) -> pd.DataFrame:
        cur_table = cast(QTableView, self.view.tFixedData)
        cur_model = cast(DataToPandas, cur_table.model())
        return cur_model._data


    ####################################
    # Обработчик кнопки Редактирование #
    ####################################
    def on_additional_clicked(self):
        rbtn = cast(QRadioButton, self.view.buttonGroup.checkedButton())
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
        if self.view.tFixedData is not None and cur_model is not None:
            # Берем индекс по первой строке для режимов bad_lines
            if not self.view.rbEditRow.isChecked():
                self.view.tFixedData.setFocus()
                index = cur_model.index(0,0)
                self.view.tFixedData.setCurrentIndex(index)
                mode = 'bad_lines'
            # Определяем какой список битых строк передавать
            bad_lines: list[list[str]] | None = []
            if self.view.rbEditNotFixed.isChecked():
                bad_lines = self.new_bad_lines_list
            elif self.view.rbEditSource.isChecked():
                bad_lines = self.bad_lines_list
            elif self.view.rbEditFixed.isChecked():
                all_rows: list[int] = list(range(cur_model.rowCount()))
                bad_lines = [nested for nested in create_rows_list(cur_model, all_rows)]
            else:
                mode = 'edit_row'

            current_index = self.view.tFixedData.currentIndex()

            if self.view.rbEditRow.isCheckable() and not current_index.isValid():
                QMessageBox.warning(self.view, 'Предупреждение', 'Выделите строку для редактирования.')
                return

            if current_index is not None and current_index.isValid():
                dialog_edit_row = DialogEditRow(parent=self.view)
                dialog_edit_row.setWindowTitle('Редактирование битых строк')
                dialog_edit_row_contr = DialogEditRowController(
                                            dialog_edit_row,
                                            row_index=current_index,
                                            parent = dialog_edit_row,
                                            sep = self.data_config.csv_separator,
                                            bad_lines = bad_lines,
                                            mode = mode,
                                            )
                dialog_edit_row_contr.fill_data_row()
                customize_window_size(self.view, dialog_edit_row, percent_width=95, percent_height=90)
                if dialog_edit_row.exec() == QDialog.DialogCode.Accepted:
                    if not self.view.rbEditRow.isChecked():
                        new_header_list = self.data_config.new_headers.get(self.data_config.file_name)
                        # Получаем исправленные в ручном режиме строки (при редактировании списков bad_lines)
                        bad_lines_fixed: dict | None = dialog_edit_row_contr.get_fixed_data()
                        if bad_lines_fixed and isinstance(bad_lines_fixed.get('data'), pd.DataFrame):
                            # Исправленные строки
                            df_fixed: pd.DataFrame = bad_lines_fixed['data']
                            # Переписываем список не исправленных строк
                            not_fixed_list: list | None = bad_lines_fixed['bad_lines_list']
                            self.new_bad_lines_list = not_fixed_list if not_fixed_list else None
                            if new_header_list:
                                df_fixed.columns = new_header_list
                            not_fixed_count = len(self.new_bad_lines_list) if self.new_bad_lines_list else 0
                            # Режим Не исправленные строки
                            if self.view.rbEditNotFixed.isChecked():
                                df = self.source_df
                                # Объединяем строки в таблице и исправленные вручную
                                df: pd.DataFrame = pd.concat([df, df_fixed], ignore_index=True)
                                self.source_df = df
                                cur_model.update_data(df)
                                self.view.ptxtInfo.appendPlainText(
                                                                    f'Выбран режим «{rbtn.text()}», '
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
                    else:
                        self.view.ptxtInfo.appendPlainText(
                                                            f'Выполнено ручное редактирование строки {current_index.row()}.'
                                                        )


    ########################
    # Обработчик кнопки OK #
    ########################
    def on_ok_clicked(self):
        self.view.accept()


    ############################
    # Обработчик кнопки Cancel #
    ############################
    def on_cancel_clicked(self):
        self.view.reject()


