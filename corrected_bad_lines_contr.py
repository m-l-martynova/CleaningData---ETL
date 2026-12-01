import pandas as pd
from typing import cast
from views import DialogCorrectedBadLinesView
from PySide6.QtCore import QObject
from data_to_pandas import DataToPandas
from configs import DataConfig


#####################################################
# Контроллер редактирования строк                   #
# Реализована возможность использования драг и дроп #
#####################################################
class DialogCorrectedBadLinesController(QObject):
    def __init__(self, dialog_view: DialogCorrectedBadLinesView, data_config: DataConfig, df: pd.DataFrame, new_bad_lines_list: list | None, parent=None):
        super().__init__(parent)
        self.view = dialog_view
        self.data_config = data_config
        self.new_bad_lines_list = new_bad_lines_list
        self.model = DataToPandas(df)

        self.view.tFixedData.setModel(self.model)
        self.model.update_data(df)

        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)



    def get_fixed_data(self) -> pd.DataFrame:
        return self.model._data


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


