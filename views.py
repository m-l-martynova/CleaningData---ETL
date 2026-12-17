from typing import cast

from PySide6.QtWidgets import (QMainWindow, QDialog, QListView, QVBoxLayout, QAbstractItemView, QHeaderView,
                               QLabel, QLineEdit, QMessageBox)
from PySide6.QtCore import Signal, QRegularExpression, Qt
from PySide6.QtGui import QRegularExpressionValidator, QCloseEvent

from ui_main import Ui_MainWindow
from ui_preview import Ui_DialogPreview
from ui_dialog_simple_template import Ui_DialogSimpleTemplate
from ui_settings import Ui_DialogSettings
from ui_edit_row import Ui_DialogEditRow
from ui_fixed_bad_lines import Ui_FixedBadLines


# GUI из QT Designer
# ==================

# Главное окно
# =============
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
    def __init__(self, header: QHeaderView, may_be_empty: bool = True, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        # Флаг - могут быть пустые значения
        self.may_be_empty: bool = may_be_empty
        # Словарь имя колонки: поле ввода
        self.columns_edits_dict: dict[str, QLineEdit] = {}
        self.data_dict: dict[str, str] = {}
        self.msg_error = 'Заполните хотя бы одну строку.' if self.may_be_empty else 'Данные заполнены не полностью.'
        model = header.model()

        self.setWindowTitle('Вставка строки')
        self.lbCaptionMainControl.setText('Введите значения для колонок:')
        layout = cast(QVBoxLayout, self.frMainControl.layout())
        for col in range(header.count()):
            col_name = model.headerData(col, Qt.Orientation.Horizontal)
            label = QLabel(col_name)
            edit = QLineEdit()
            layout.addWidget(label)
            layout.addWidget(edit)
            self.columns_edits_dict[col_name] = edit
            self.data_dict[col_name] = ''

        # Обработчики кнопок
        self.btnOK.clicked.connect(self.on_ok_clicked)
        self.btnCancel.clicked.connect(self.on_cancel_clicked)

    # Кнопка OK
    # =========
    def on_ok_clicked(self):
        for col_name, edit in self.columns_edits_dict.items():
            self.data_dict[col_name] = edit.text().strip()
        has_data = any(self.data_dict.values()) if self.may_be_empty else all(self.data_dict.values())
        if not has_data:
            QMessageBox.critical(self, 'Ошибка', self.msg_error)
            return
        self.accept()

    # Кнопка Cancel
    # =============
    def on_cancel_clicked(self):
        self.reject()

