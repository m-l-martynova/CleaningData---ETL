from PySide6.QtWidgets import QLineEdit, QListView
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
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.setDropAction(Qt.DropAction.MoveAction)
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasText():
            # Полностью заменяем текст в поле
            self.setText(event.mimeData().text())
            event.setDropAction(Qt.DropAction.MoveAction)
            event.accept()
        else:
            event.ignore()

