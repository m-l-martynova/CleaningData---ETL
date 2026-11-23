from PySide6.QtGui import QUndoCommand
from PySide6.QtCore import Qt, QModelIndex


#########################################################################
# Кастомный класс отмены для редактирования строки в таблице QTableView #
#########################################################################
class UndoRedoEditRow(QUndoCommand):
    def __init__(self, model, row: int, old_values: list, new_values: list):
        super().__init__(f"Изменение строки {row}")
        self.model = model
        self.row = row
        self.old_values = old_values
        self.new_values = new_values

    def undo(self):
        for col, val in enumerate(self.old_values):
            self.model.setData(self.model.index(self.row, col), val)

    def redo(self):
        for col, val in enumerate(self.new_values):
            self.model.setData(self.model.index(self.row, col), val)


#########################################################################
# Кастомный класс отмены для редактирования ячейки в таблице QTableView #
#########################################################################
class UndoRedoEditCell(QUndoCommand):
    def __init__(self, model, index: QModelIndex, old_val, new_val):
        super().__init__(f"Изменение ячейки ({index.row()}, {index.column()})")
        self.model = model
        self.row = index.row()
        self.col = index.column()
        self.old_val = old_val
        self.new_val = new_val

    def redo(self):
        self._apply_value(self.new_val)

    def undo(self):
        self._apply_value(self.old_val)

    def _apply_value(self, val):
        # Записываем напрямую в DataFrame (минуя повторный вызов setData)
        self.model._data.iat[self.row, self.col] = val
        idx = self.model.index(self.row, self.col)
        self.model.dataChanged.emit(
            idx, idx, [Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole]
        )
