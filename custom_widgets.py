from PySide6.QtWidgets import (QLineEdit, QListView, QHBoxLayout, QLabel, QProgressBar,
                               QFrame, QStatusBar)
from  PySide6.QtCore import QMimeData, Qt
from PySide6.QtGui import QDrag, QStandardItemModel, QPixmap, QPainter, QColor

# Кастомные виджеты для перетаскивания значений между QListView и QLineEdit (Google)
###################################################################
# Кастомный класс QListView: отдает сразу текст                   #
# и при успешном броске (MoveAction) удаляет перетащенный элемент #
###################################################################
class ListViewTextDrag(QListView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragEnabled(True)

    def startDrag(self, supportedActions):
        index = self.currentIndex()
        if not index.isValid():
            return

        text = str(index.data(Qt.ItemDataRole.DisplayRole))
        mime_data = QMimeData()
        mime_data.setText(text)

        drag = QDrag(self)
        drag.setMimeData(mime_data)

        # Необязательно: создаем красивую плашку с текстом, которая будет лететь за курсором
        pixmap = QPixmap(200, 28)
        pixmap.fill(QColor(230, 240, 255, 220))  # светло-голубой полупрозрачный фон
        painter = QPainter(pixmap)
        painter.drawText(pixmap.rect().adjusted(8, 0, -8, 0), Qt.AlignmentFlag.AlignVCenter, text)
        painter.end()
        drag.setPixmap(pixmap)


        # Запускаем перетаскивание в режиме перемещения (MoveAction)
        result = drag.exec(Qt.DropAction.MoveAction)

        # Если QLineEdit успешно принял данные, удаляем строку из левого списка
        model = self.model()
        if result == Qt.DropAction.MoveAction and isinstance(model, QStandardItemModel):
            model.removeRow(index.row())

#########################################################################
# Кастомный QLineEdit: при броске полностью заменяет старый текст новым #
#########################################################################
class LineEditDropReplace(QLineEdit):
    def __init__(self, text="", parent=None, replace_text: bool = False):
        super().__init__(text, parent)
        self.replace_text: bool = replace_text
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.setDropAction(Qt.DropAction.MoveAction)
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasText():
            if self.replace_text:
                # Добавляем текст в конец
                self.setText(f'{self.text()} {event.mimeData().text()}')
            else:
                # Полностью заменяем текст в поле
                self.setText(event.mimeData().text())
            event.setDropAction(Qt.DropAction.MoveAction)
            event.accept()
        else:
            event.ignore()


#################################################
# Кастомный контейнер для статусбара для потока #
#################################################
class TaskStatusWidget(QFrame):
    def __init__(self, title: str, status_bar, parent=None):
        super().__init__(parent)
        self.status_bar: QStatusBar = status_bar

        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 0, 6, 0)
        layout.setSpacing(6)
        self.frLeft = QFrame()

        # Название задачи (например, "Сохранение..." или "Загрузка...")
        self.lbTitle = QLabel(title)
        self.lbTitle.setMinimumWidth(20)
        self.lbTitle.setMaximumWidth(120)
        # Прогресс-бар
        self.progressBar = QProgressBar()
        self.progressBar.setRange(0, 100)
        self.progressBar.setFixedWidth(130)
        self.progressBar.setTextVisible(True)

        layout.addStretch(1)
        layout.addWidget(self.lbTitle)
        layout.addWidget(self.progressBar)

        # Виджет сам добавляет себя в переданный statusBar справа
        status_bar.addPermanentWidget(self)

        self.setVisible(False)

