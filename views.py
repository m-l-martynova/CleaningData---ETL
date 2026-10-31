from PySide6.QtWidgets import QMainWindow, QDialog, QPlainTextEdit
from ui_main import Ui_MainWindow
from ui_loader import Ui_DialogLoader
from ui_choice_sheets import Ui_DialogChoiceSheets

class MainView(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

class DialogLoaderView(QDialog, Ui_DialogLoader):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        # Делаем серый фон у ptxtForButtonApply в рантайме
        # (в дизайнере остался белый для видимости)
        self.ptxtForButtonApply.setStyleSheet("background-color: transparent; border: none;")

class DialogChoiceSheets(QDialog, Ui_DialogChoiceSheets):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
