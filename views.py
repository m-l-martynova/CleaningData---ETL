from typing import cast
from PySide6.QtWidgets import QMainWindow, QDialog, QListView, QVBoxLayout, QAbstractItemView
from PySide6.QtCore import Signal
from ui_main import Ui_MainWindow
from ui_loader import Ui_DialogLoader
from ui_dialog_simple_template import Ui_DialogSimpleTemplate

# Главное окно
class MainView(QMainWindow, Ui_MainWindow):
    # Объявляем сигнал закрытия окна
    window_closing = Signal()
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.progressBar.setVisible(False)
        self.lbFileInfo.clear()
        self.lbMacros.clear()

        def closeEvent(self, event):
            # Просто испускаем сигнал при закрытии
            self.window_closing.emit()
            event.accept()


# Загрузка файлов Excel и CSV
class DialogLoaderView(QDialog, Ui_DialogLoader):
    def __init__(self, mode: str, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.mode = mode # Excel или CSV
        self.tabData.clear() 
        self.tabInfo.clear()
        if mode == 'CSV':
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
        layout = cast(QVBoxLayout, self.frTop.layout())
        layout.addWidget(self.lstvChoice)
        self.lbText.setText('Укажите один или несколько листов:')
