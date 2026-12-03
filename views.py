from typing import cast
from PySide6.QtWidgets import QMainWindow, QDialog, QListView, QVBoxLayout, QAbstractItemView
from PySide6.QtCore import Signal, QRegularExpression
from PySide6.QtGui import QRegularExpressionValidator, QCloseEvent
from ui_main import Ui_MainWindow
from ui_preview import Ui_DialogPreview
from ui_dialog_simple_template import Ui_DialogSimpleTemplate
from ui_settings import Ui_DialogSettings
from ui_edit_row import Ui_DialogEditRow

# Главное окно
class MainView(QMainWindow, Ui_MainWindow):
    # Объявляем сигнал закрытия окна
    window_closing = Signal(QCloseEvent)
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.ptxtFileInfo.setVisible(False)
        self.lbMacros.setVisible(False)

    def closeEvent(self, event: QCloseEvent) -> None:
        # Отправляем событие в контроллер, но НЕ вызываем здесь event.accept()
        self.window_closing.emit(event)

# Загрузка файлов Excel и CSV
class DialogPreviewView(QDialog, Ui_DialogPreview):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.tabData.clear()
        self.tabInfo.clear()


# Выбор листов для загрузки файла Excel
# (создается по шаблону, созданному в дизайнере)
class DialogChoiceSheets(QDialog, Ui_DialogSimpleTemplate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.setWindowTitle('Выбор листов')
        self.frInfo.setVisible(False)
        self.lstvChoice = QListView()
        self.lstvChoice.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        layout = cast(QVBoxLayout, self.frMainControl.layout())
        layout.addWidget(self.lstvChoice)
        self.lbCaptionMainControl.setText('Укажите один или несколько листов:')

# Настройки
class DialogSettings(QDialog, Ui_DialogSettings):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        # Разрешит любое количество цифр (0 и больше), без верхней границы
        validator = QRegularExpressionValidator(QRegularExpression(r"\d*"), self)
        self.count_rows_preview.setValidator(validator)
        self.count_rows.setValidator(validator)

# Ручное редактирование строки
class DialogEditRow(QDialog, Ui_DialogEditRow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

# Просмотр таблицы битых строк CSV после попытки исправления
class DialogFixedBadLinesView(QDialog, Ui_DialogSimpleTemplate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.setWindowTitle('Результат исправления битых строк')
        self.frInfo.setFixedWidth(350)
        self.btnAdditional.setText('Редактирование')
        self.chbAdditional.setVisible(False)
        self.rbAdditional_1.setText('Редактировать только не исправленные строки')
        self.rbAdditional_2.setText('Редактировать все загруженные битые строки')
        self.rbAdditional_3.setText('Редактировать текущую строку')
        self.lbCaptionMainControl.setVisible(False)
        self.ptxtInfo.clear()

