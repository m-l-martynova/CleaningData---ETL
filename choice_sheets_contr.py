import pandas as pd
from views import DialogChoiceSheets
from PySide6.QtWidgets import (QListView, QPushButton, QWidget, QMessageBox)
from PySide6.QtCore import QStringListModel

class DialogChoiceSheetsController:
    def __init__(self, file_path: str, dialog_view: DialogChoiceSheets):
        self.file_path = file_path
        self.view = dialog_view
        self._selected_sheets = []
        self.model = QStringListModel()
        excel_file = pd.ExcelFile(self.file_path)
        sheet_names = [str(name) for name in excel_file.sheet_names]
        self.model.setStringList(sheet_names)
        self.view.lstvChoice.setModel(self.model)

        # Подключаем кнопку OK
        self.view.buttonBox.accepted.connect(self.on_accept_clicked)      
    
    ########################
    # Обработчик кнопки OK #
    ########################
    def on_accept_clicked(self):
        # Получаем список выбранных индексов из ListView
        selected_indexes = self.view.lstvChoice.selectedIndexes()
        self._selected_sheets = [index.data() for index in selected_indexes]
        print(self._selected_sheets)


