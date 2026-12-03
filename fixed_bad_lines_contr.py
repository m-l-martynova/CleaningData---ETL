import pandas as pd
from typing import cast
from views import DialogFixedBadLinesView
from PySide6.QtCore import QObject
from PySide6.QtWidgets import QTableView, QVBoxLayout, QDialog
from data_to_pandas import DataToPandas
from views import DialogEditRow
from edit_row_contr import DialogEditRowController
from util_qt import customize_window_size, set_equal_interactive_columns
from util_data import clear_df
from configs import DataConfig


###############################################################
# Контроллер просмотра результатов редактирования битых строк #
###############################################################
class DialogFixedBadLinesController(QObject):
    def __init__(self, dialog_view: DialogFixedBadLinesView, parent_width: int,
                 data_config: DataConfig, df: pd.DataFrame,
                 bad_lines_list: list, new_bad_lines_list: list | None,
                 parent=None):
        super().__init__(parent)
        self.view = dialog_view
        self.estimated_width = parent_width
        self.data_config = data_config
        # Исходный список битых строк
        self.bad_lines_list = bad_lines_list
        # Список не исправленных битых строк
        self.new_bad_lines_list = new_bad_lines_list
        self.source_df: pd.DataFrame = df
        self.tFixedData: QTableView | None = None


        # Обработчики кнопок
        self.view.btnAdditional.clicked.connect(self.on_additional_clicked)
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)


    #####################################
    # Выводим исправленные битые строки #
    #####################################
    def show_data (self, count_bad_lines: int):
        # Определяем ширину для таблиц
        width_table = self.estimated_width - self.view.frInfo.minimumWidth()
        layout = cast(QVBoxLayout, self.view.frMainControl.layout())
        cur_model = DataToPandas(self.source_df)
        cur_table = QTableView()
        cur_table.setModel(cur_model)
        cur_model.update_data(self.source_df)
        # Настройка отображения колонок (равные столбцы)
        set_equal_interactive_columns(cur_table, self.source_df.shape[1], width_table)
        cur_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")
        self.tFixedData = cur_table
        if self.tFixedData:
            layout.addWidget(self.tFixedData)

        self.view.ptxtInfo.setPlainText(f'Всего битых строк: {count_bad_lines}.\n'
                                        f'Автоматически успешно исправлено: {cur_model.rowCount()}.\n'
                                        f'Не удалось автоматически исправить: {len(self.new_bad_lines_list) if self.new_bad_lines_list else 0}')


    #####################################
    # Получаем подтвержденный результат #
    #####################################
    def get_fixed_data(self) -> pd.DataFrame:
        cur_table = cast(QTableView, self.tFixedData)
        cur_model = cast(DataToPandas, cur_table.model())
        return cur_model._data


    ####################################
    # Обработчик кнопки Редактирование #
    ####################################
    def on_additional_clicked(self):
        # Если стоит режим редактирования только неисправленых строк, а их нет, то выходим
        if not self.new_bad_lines_list and self.view.rbAdditional_1.isChecked():
            return

        if self.tFixedData is not None:
            cur_model = cast(DataToPandas, self.tFixedData.model())
        if self.tFixedData is not None and cur_model is not None:
            # Берем индекс по первой строке для режимов
            # Редактировать только не исправленные строки или Редактировать все загруженные битые строки
            if not self.view.rbAdditional_3.isChecked():
                self.tFixedData.setFocus()
                index = cur_model.index(0,0)
                self.tFixedData.setCurrentIndex(index)
                mode = 'bad_lines'
            # Определяем какой список битых строк передавать
            if self.view.rbAdditional_1.isChecked():
                bad_lines = self.new_bad_lines_list
            elif self.view.rbAdditional_2.isChecked():
                bad_lines = self.bad_lines_list
            else:
                bad_lines = None
                mode = 'edit_row'

            current_index = self.tFixedData.currentIndex()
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
                if not self.view.rbAdditional_3.isChecked():
                    new_header_list = self.data_config.new_headers.get(self.data_config.file_name)
                    # Получаем исправленные в ручном режиме строки (при редактировании списков)
                    bad_lines_fixed: dict | None = dialog_edit_row_contr.get_fixed_data()
                    if bad_lines_fixed and isinstance(bad_lines_fixed.get('data'), pd.DataFrame):
                        df_fixed: pd.DataFrame = bad_lines_fixed['data']
                        df_fixed = clear_df(df_fixed)
                        if new_header_list:
                            df_fixed.columns = new_header_list
                        # Режим Редактировать только не исправленные строки
                        if self.view.rbAdditional_1.isChecked():
                            df = self.source_df
                            # Объединяем строки в таблице и исправленные вручную
                            df: pd.DataFrame = pd.concat([df, df_fixed], ignore_index=True)
                            cur_model.update_data(df)
                            self.view.ptxtInfo.appendPlainText(
                                                                f'Выполнено ручное редактирование не исправленных строк, '
                                                                f'исправлено строк: {df_fixed.shape[0]}.'
                                                              )
                        # Режим Редактировать все загруженные битые строки
                        if self.view.rbAdditional_2.isChecked():
                            cur_model.update_data(df_fixed)
                            self.view.ptxtInfo.appendPlainText(
                                                                f'Автоматически исправленные строки удалены. '
                                                                f'Выполнено ручное редактирование всех загруженных битых строк, '
                                                                f'исправлено строк: {df_fixed.shape[0]}.'
                                                               )
                else:
                    pass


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


