# Диалог для выбора листов Excel 
# (для последующей загрузки главным контроллером)
import pandas as pd
from views import DialogChoiceSheets
from PySide6.QtWidgets import (QListView, QPushButton, QWidget, QMessageBox, QDialogButtonBox)
from PySide6.QtCore import QStringListModel
from util_files import get_excel_info

class DialogChoiceSheetsController:
    def __init__(self, file_path: str, dialog_view: DialogChoiceSheets):
        self.file_path = file_path
        self.view = dialog_view
        self._selected_sheets = []
        self.model = QStringListModel()
        # Получаем информацию о файле
        self.excel_info: dict = get_excel_info(self.file_path)
        # Формируем список для модели
        info_lines = [
            f"{sheet}  [Строк: {r} | Столбцов: {c}]"
            for sheet, (r, c) in self.excel_info.items()
        ]
        self.model.setStringList(info_lines)
        self.view.lstvChoice.setModel(self.model)

        # Т.к. в дизайнере был использован buttonBox, 
        # то приходится вытаскивать кнопку OK
        self.ok_button = self.view.buttonBox.button(QDialogButtonBox.StandardButton.Ok)
        if self.ok_button:
            # Подключаем кнопку OK
            self.ok_button.clicked.connect(self.on_accept_clicked)

    ####################################
    # Получаем список выбранных листов #
    # ##################################
    def get_selected_sheets(self) -> list:
        # Получаем список выбранных индексов из ListView
        selected_indexes = self.view.lstvChoice.selectedIndexes()
        sheet_names = list(self.excel_info.keys())
        self._selected_sheets = [sheet_names[index.row()] for index in selected_indexes]
        return self._selected_sheets
        
    
    ########################
    # Обработчик кнопки OK #
    ########################
    def on_accept_clicked(self):
        if not self.view.lstvChoice.selectionModel().hasSelection():
            QMessageBox.warning(self.view, 'Внимание', 'Выберите хотя бы один лист или нажмите Отмена.')
            return
        self.view.accept()


