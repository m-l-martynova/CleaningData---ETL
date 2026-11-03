from PySide6.QtWidgets import QMainWindow, QDialog, QDialogButtonBox
from ui_main import Ui_MainWindow
from ui_loader import Ui_DialogLoader
from ui_choice_sheets import Ui_DialogChoiceSheets

class MainView(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

class DialogLoaderExcelView(QDialog, Ui_DialogLoader):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        # Делаем серый фон у ptxtForButtonApply в рантайме
        # (первоначально оставляла в дизайнере белый для видимости)
        self.ptxtForButtonApply.setStyleSheet("background-color: transparent; border: none;")
        # Задаем для кнопки Cancel русское Отмена (т.к. был использован buttonBox)
        self.cancel_button = self.buttonBox.button(QDialogButtonBox.StandardButton.Cancel)
        if self.cancel_button: self.cancel_button.setText("Отмена")

class DialogLoaderCsvView(QDialog, Ui_DialogLoader):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

class DialogChoiceSheets(QDialog, Ui_DialogChoiceSheets):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.cancel_button = self.buttonBox.button(QDialogButtonBox.StandardButton.Cancel)
        if self.cancel_button: self.cancel_button.setText("Отмена")
