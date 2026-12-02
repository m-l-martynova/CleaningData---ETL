import pandas as pd
from typing import cast
from views import DialogFixedBadLinesView
from PySide6.QtCore import QObject
from PySide6.QtWidgets import QTableView, QVBoxLayout
from data_to_pandas import DataToPandas
from util_qt import set_model_to_table
from configs import DataConfig


#####################################################
# Контроллер редактирования строк                   #
# Реализована возможность использования драг и дроп #
#####################################################
class DialogFixedBadLinesController(QObject):
    def __init__(self, dialog_view: DialogFixedBadLinesView, parent_width: int,
                 data_config: DataConfig, df: pd.DataFrame, new_bad_lines_list: list | None, parent=None):
        super().__init__(parent)
        self.view = dialog_view
        self.estimated_width = parent_width
        self.data_config = data_config
        self.new_bad_lines_list = new_bad_lines_list
        self.model = DataToPandas(df)
        self.tFixedData: QTableView | None = None

        if self.new_bad_lines_list:
            self.view.btnAdditional.setEnabled(True)

        # Обработчики кнопок
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)


    def get_fixed_data(self) -> pd.DataFrame:
        return self.model._data


    def set_display_parameters(self, count_bad_lines: int):
        # Определяем ширину для таблиц
        width_table = self.estimated_width - self.view.frInfo.minimumWidth()
        layout = cast(QVBoxLayout, self.view.frMainControl.layout())
        self.tFixedData = set_model_to_table(self.model._data, width_table)
        if self.tFixedData:
            layout.addWidget(self.tFixedData)

        self.view.ptxtInfo.setPlainText(f'Всего битых строк: {count_bad_lines}.\n'
                                        f'Успешно исправлено: {self.model.rowCount()}.\n'
                                        f'Не удалось исправить: {len(self.new_bad_lines_list) if self.new_bad_lines_list else 0}')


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


