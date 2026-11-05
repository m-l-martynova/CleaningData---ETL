from PySide6.QtWidgets import QMainWindow, QDialog, QListView, QVBoxLayout, QAbstractItemView
from ui_main import Ui_MainWindow
from ui_loader import Ui_DialogLoader
from ui_dialog_simple_template import Ui_DialogSimpleTemplate
import typing

# Главное окно
class MainView(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.progressBar.setVisible(False)

# Загрузка файлов Excel
class DialogLoaderExcelView(QDialog, Ui_DialogLoader):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

# Загрузка файлов CSV
class DialogLoaderCsvView(QDialog, Ui_DialogLoader):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.ptxtForButtonApply.setPlainText('Укажите заголовок и нажмите кнопку Применить')
        self.btnLoadSource.setText('Загрузить первоначальный вариант данных')

# Выбор листов для загрузки файла Excel 
# (создается по шаблону, созданному в дизайнере)
class DialogChoiceSheets(QDialog, Ui_DialogSimpleTemplate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.setWindowTitle('Выбор листов')
        self.lstvChoice = QListView()
        self.lstvChoice.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        layout = typing.cast(QVBoxLayout, self.frTop.layout())
        layout.addWidget(self.lstvChoice)
        self.lbText.setText('Укажите один или несколько листов:')
