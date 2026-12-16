import pandas as pd
from PySide6.QtGui import QUndoCommand
from PySide6.QtCore import Qt, QModelIndex


# Классы для очереди undo-redo (ИИ Google)
# ========================================

# region Отмена для строки
# ========================

class UndoRedoEditRow(QUndoCommand):
    """ Отмена редактирования строки в таблице QTableView."""

    def __init__(self, model, row: int, old_values: list, new_values: list):
        super().__init__(f"Изменение строки {row}")
        self.model = model
        self.row = row
        self.old_values = old_values
        self.new_values = new_values

    def undo(self):
        self._apply_row(self.old_values)

    def redo(self):
        self._apply_row(self.new_values)

    def _apply_row(self, values: list):
        for col, val in enumerate(values):
            try:
                converted = self.model.convert_cell_value(col, val)
                self.model._data.iat[self.row, col] = converted
            except (ValueError, TypeError, OverflowError):
                pass

        if values:
            left_idx = self.model.index(self.row, 0)
            right_idx = self.model.index(self.row, len(values) - 1)
            self.model.dataChanged.emit(
                left_idx, right_idx, [Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole]
            )

# endregion


# region Отмена для ячейки
# ========================
class UndoRedoEditCell(QUndoCommand):
    """Отмена редактирования ячейки в таблице QTableView."""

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
        self.model._data.iat[self.row, self.col] = val
        idx = self.model.index(self.row, self.col)
        self.model.dataChanged.emit(
            idx, idx, [Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole]
        )

# endregion

# region Для нескольких строк
# ===========================

class UndoRedoAddRows(QUndoCommand):
    """Отмена добавления строк в таблицу QTableView через pd.concat."""

    def __init__(
        self,
        model,
        new_rows_df: pd.DataFrame,
        description: str = "Добавление строк в конец",
    ):
        super().__init__(description)
        self.model = model
        self.new_rows_df = new_rows_df.copy()

        self.start_row = len(self.model._data)
        self.old_dtypes = self.model._data.dtypes.to_dict()

    def redo(self) -> None:
        self.model.append_dataframe(self.new_rows_df)

    def undo(self) -> None:
        self.model.remove_rows_from(self.start_row, self.old_dtypes)

# endregion
