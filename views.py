from PySide6.QtWidgets import QMainWindow, QDialog, QPlainTextEdit
from ui_main import Ui_MainWindow
from ui_loader import Ui_DialogLoader

class MainView(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

class DialogLoaderView(QDialog, Ui_DialogLoader):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.ptxtInfo.setStyleSheet("background-color: transparent; border: none;")
        self.ptxtForButtonApply.setStyleSheet("background-color: transparent; border: none;")
