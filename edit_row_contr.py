from views import DialogEditRow
from PySide6.QtCore import QModelIndex, QPersistentModelIndex, Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout
from PySide6.QtGui import QStandardItemModel, QStandardItem
from custom_widgets import LineEditDropReplace
from util_qt import clear_layout

#####################################################
# Контроллер редактирования строк                   #
# Реализована возможность использования драг и дроп #
#####################################################
class DialogEditRowController:
    def __init__(self, dialog_view: DialogEditRow, row_index: QModelIndex):
        self.view = dialog_view
        # Сохраняем постоянный индекс строки (не сломается, если таблица обновится)
        self.row_index = QPersistentModelIndex(row_index)
        # Заготовка для данных листвью
        self.lstv_data = QStandardItemModel()
        # Присваиваем в кастомный ListViewTextDrag данные из строки
        self.view.lstvSourceData.setModel(self.lstv_data)
        # Словарь номер колонки: кастомный эдит
        self.columns_edits_dict: dict[int, LineEditDropReplace] = {}

        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)

    ####################
    # Заполняем данные #
    ####################
    def fill_data(self):
        if not self.row_index.isValid():
            return
        self.columns_edits_dict.clear()
        self.lstv_data.clear()
        clear_layout(self.view.LayoutRight)

        # Номер строки
        row = self.row_index.row()
        # Модель (данные) строки
        model_row = self.row_index.model()
        layout: QVBoxLayout = self.view.LayoutRight

        for col in range(model_row.columnCount()):
            cell_index = model_row.index(row, col)
            value = str(model_row.data(cell_index, Qt.ItemDataRole.DisplayRole) or "")
            header = model_row.headerData(col, Qt.Orientation.Horizontal, Qt.ItemDataRole.DisplayRole)
            # Если над колонкой есть нормальный заголовок, то записываем значение в эдит,
            # если нет, то в листвью
            has_header: bool = header is not None and str(header).strip() != "" and str(header) != str(col)
            label = QLabel(str(header))
            layout.addWidget(label)
            line_edit = LineEditDropReplace()
            layout.addWidget(line_edit)
            if has_header:
                line_edit.setText(value)
            else:
                if value:
                    item = QStandardItem(value)
                    item.setEditable(False)
                    self.lstv_data.appendRow(item)
            self.columns_edits_dict[col] = line_edit


    #############################################################
    # Сохраняем значения из полей обратно в ту же строку модели #
    #############################################################
    def save_changes(self):
        if not self.row_index.isValid():
            return

        model_row = self.row_index.model()
        row = self.row_index.row()

        for col, line_edit in self.columns_edits_dict.items():
            cell_index = model_row.index(row, col)
            model_row.setData(cell_index, line_edit.text(), Qt.ItemDataRole.EditRole)


    ########################
    # Обработчик кнопки OK #
    ########################
    def on_ok_clicked(self):
        self.save_changes()
        self.view.accept()



    ############################
    # Обработчик кнопки Cancel #
    ############################
    def on_cancel_clicked(self):
        self.view.reject()
