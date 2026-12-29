from typing import cast

from PySide6.QtWidgets import QDialog, QListView, QVBoxLayout, QAbstractItemView
from PySide6.QtCore import QRegularExpression
from PySide6.QtGui import QRegularExpressionValidator

from ui.ui_preview import Ui_DialogPreview
from ui.ui_dialog_simple_template import Ui_DialogSimpleTemplate
from ui.ui_settings import Ui_DialogSettings
from ui.ui_edit_row import Ui_DialogEditRow
from ui.ui_fixed_bad_lines import Ui_FixedBadLines


# GUI из QT Designer
# ==================

# Загрузка файлов
# ===============
class DialogPreviewView(QDialog, Ui_DialogPreview):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.tabData.clear()
        self.tabInfo.clear()


# Выбор листов для загрузки файла Excel
# =====================================
class DialogChoiceSheets(QDialog, Ui_DialogSimpleTemplate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.setWindowTitle('Выбор листов')
        self.lstvChoice = QListView()
        self.lstvChoice.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        layout = cast(QVBoxLayout, self.frMainControl.layout())
        layout.addWidget(self.lstvChoice)
        self.lbCaptionMainControl.setText('Укажите один или несколько листов:')


# Настройки
# =========
class DialogSettings(QDialog, Ui_DialogSettings):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        # Разрешит любое количество цифр (0 и больше), без верхней границы
        validator = QRegularExpressionValidator(QRegularExpression(r"\d*"), self)
        self.count_rows_preview.setValidator(validator)
        self.count_rows.setValidator(validator)


# Ручное редактирование строки или битых строк
# ============================================
class DialogEditRow(QDialog, Ui_DialogEditRow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)


# Редактор битых строк
# ====================
class DialogFixedBadLinesView(QDialog, Ui_FixedBadLines):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.frInfo.setFixedWidth(350)
        self.ptxtInfo.clear()

# Вставка строки
# ==============
class DialogInsertRow(QDialog, Ui_DialogSimpleTemplate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

        self.setWindowTitle('Вставка строки')
        self.lbCaptionMainControl.setText('Введите значения для колонок:')
