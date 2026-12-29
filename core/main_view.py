from typing import cast

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QMainWindow, QCheckBox, QFormLayout
from PySide6.QtGui import QCloseEvent

from ui.ui_main import Ui_MainWindow
from core.util_qt import clear_layout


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

    # Закрываем окно
    # ==============
    def closeEvent(self, event: QCloseEvent) -> None:
        # Отправляем событие в контроллер, но НЕ вызываем здесь event.accept()
        self.window_closing.emit(event)

    # Создание виджетов для трансформации
    # ===================================
    def create_transform_widgets(self, text: str):
        layout = cast(QFormLayout, self.formLayoutTransformControls)
        clear_layout(layout)
        if text == '':
            return
        if text == 'Выделить категории':
            #label = QLabel('test')
            #edit = QLineEdit()
            #layout.addRow(label, edit)
            pass
        if text == 'Заполнить пустоты предыдущим':
            self.chb_ffill_all = QCheckBox('Для всей таблицы')
            layout.addRow(self.chb_ffill_all)



