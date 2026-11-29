from views import DialogEditRow
from PySide6.QtCore import QModelIndex, QPersistentModelIndex, Qt, QObject
from PySide6.QtWidgets import QLabel, QVBoxLayout
from PySide6.QtGui import QStandardItemModel, QStandardItem, QUndoStack
from custom_widgets import LineEditDropReplace
from util_qt import clear_layout
from undo_redo import UndoRedoEditRow

#####################################################
# Контроллер редактирования строк                   #
# Реализована возможность использования драг и дроп #
#####################################################
class DialogEditRowController(QObject):
    def __init__(self, dialog_view: DialogEditRow, row_index: QModelIndex | None, undo_stack: QUndoStack, parent=None,
                 mode: str = 'edit_row', sep: str | None = None, bad_lines: list [str] | None = None):
        super().__init__(parent)
        self.view = dialog_view
        # edit_row - для редактирования строки в таблице, bad_lines - для редактирования битых строк
        self.mode: str = mode
        # Сохраняем постоянный индекс строки (не сломается, если таблица обновится)
        if mode == 'edit_row' and row_index is not None:
            self.row_index: QPersistentModelIndex | None = QPersistentModelIndex(row_index)
        else:
            self.row_index = None
        # Стек отмены
        self.undo_stack = undo_stack
        # Разделитель для CSV строк из bad_lines_list
        self.sep: str | None = sep
        self.bad_lines_list: list [str] | None = bad_lines
        # Модель для данных листвью
        self.lstv_model = QStandardItemModel()
        # Присваиваем в кастомный ListViewTextDrag данные из строки
        self.view.lstvSourceData.setModel(self.lstv_model)
        # Словарь номер колонки: кастомный эдит
        self.columns_edits_dict: dict[int, LineEditDropReplace] = {}
        # Список с исходными значениями ячеек строки
        self.source_data_list: list[QStandardItem] = []

        self.view.btnLoadSource.clicked.connect(self.on_load_source_clicked)
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)

    ####################
    # Заполняем данные #
    ####################
    def fill_data_row(self):
        if self.mode == 'edit_row' and self.row_index is not None:
            if not self.row_index.isValid():
                return
            self.columns_edits_dict.clear()
            self.source_data_list.clear()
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
                # если нет, то в листвью (пока убрала)
                #has_header: bool = header is not None and str(header).strip() != "" and str(header) != str(col)
                label = QLabel(str(header))
                layout.addWidget(label)
                line_edit = LineEditDropReplace()
                layout.addWidget(line_edit)
                line_edit.setText(value)
                self.columns_edits_dict[col] = line_edit
                if value:
                    item = QStandardItem(value)
                    item.setEditable(False)
                    self.source_data_list.append(item)
            # Загружаем клоны в модель через метод Загрузить в список первоначальный вариант
            self.on_load_source_clicked()


    #############################################################
    # Сохраняем значения из полей обратно в ту же строку модели #
    #############################################################
    def save_changes(self):
        if self.mode == 'edit_row' and self.row_index is not None:
            if not self.row_index.isValid():
                return
            model_row = self.row_index.model()
            row = self.row_index.row()
            # Запоминаем старые значения всей строки до изменения
            old_values = [
                model_row.data(model_row.index(row, col), Qt.ItemDataRole.EditRole)
                for col in range(model_row.columnCount())
            ]
            # Формируем список новых значений
            new_values = list(old_values)
            for col, line_edit in self.columns_edits_dict.items():
                new_values[col] = line_edit.text()
            # Если ничего не поменялось — не засоряем историю отмены
            if old_values != new_values:
                cmd = UndoRedoEditRow(model_row, row, old_values, new_values)
                self.undo_stack.push(cmd)


    ###############################################################
    # Обработчик кнопки Загрузить в список первоначальный вариант #
    ###############################################################
    def on_load_source_clicked(self):
        self.lstv_model.clear()
        if self.source_data_list:
            self.lstv_model.appendColumn([item.clone() for item in self.source_data_list])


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
