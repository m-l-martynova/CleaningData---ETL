# Диалог для выбора листов Excel
# (для последующей загрузки главным контроллером)
from views import DialogChoiceSheets
from PySide6.QtWidgets import (QMessageBox)
from PySide6.QtCore import QStringListModel, QObject

#############################################
#############################################
## Контроллер выбора листов из файла Excel ##
#############################################
#############################################

class DialogChoiceSheetsController(QObject):
    def __init__(self, file_path: str, dialog_view: DialogChoiceSheets, sheets_info: dict, parent=None):
        super().__init__(parent)
        self.file_path = file_path
        self.view = dialog_view
        self._selected_sheets = {}
        self.model = QStringListModel()
        self.sheets_info: dict = sheets_info
        # Формируем список для модели
        info_lines = [
            f"{sheet}  [Строк: {r} | Столбцов: {c}]"
            for sheet, (r, c) in self.sheets_info.items()
        ]
        self.model.setStringList(info_lines)
        self.view.lstvChoice.setModel(self.model)

        # Подключаем кнопки
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)


    ####################################
    # Получаем список выбранных листов #
    # ##################################
    def get_selected_sheets(self) -> dict:
        # Получаем список выбранных индексов из ListView
        selected_indexes = self.view.lstvChoice.selectedIndexes()
        sheet_names = list(self.sheets_info.keys())
        selected_sheets = [sheet_names[index.row()] for index in selected_indexes]
        self._selected_sheets = {name: (r, c) for name, (r,c) in self.sheets_info.items() if name in selected_sheets }
        return self._selected_sheets


    ########################
    # Обработчик кнопки OK #
    ########################
    def on_ok_clicked(self):
        if not self.view.lstvChoice.selectionModel().hasSelection():
            QMessageBox.warning(self.view, 'Внимание', 'Выберите хотя бы один лист или нажмите Отмена.')
            return
        self.view.accept()


    ############################
    # Обработчик кнопки Cancel #
    ############################
    def on_cancel_clicked(self):
        self.view.reject()
