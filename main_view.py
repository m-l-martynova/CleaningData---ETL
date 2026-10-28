from PySide6.QtWidgets import QMainWindow
from ui_main import Ui_MainWindow

class MainView(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.setupUi(self)