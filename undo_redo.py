from __future__ import annotations  # Позволяет писать типы без кавычек (Python 3.7+)
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    # Этот блок видит ТОЛЬКО Pylance/mypy, при запуске Python он игнорируется
    from data_to_pandas import DataToPandas
import pandas as pd
from PySide6.QtGui import QUndoCommand
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTableView


# Классы для очереди undo-redo (в основном ИИ Google)
# ===================================================

# region Редактирование для строки
# ================================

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


# region Редактирование для ячейки
# ================================
class UndoRedoEditCell(QUndoCommand):
    """Отмена редактирования ячейки в таблице QTableView."""

    def __init__(self, model, row, col, old_val, new_val):
        super().__init__(f"Изменение ячейки ({row}, {col})")
        self.model = model
        self.row = row
        self.col = col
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

# region Добавление нескольких строк в конец
# ==========================================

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


# region Вставка строки выше предыдущей
# =====================================

class UndoRedoInsertRowAbove(QUndoCommand):
    """Отмена добавления строки выше предыдущей в таблицу QTableView."""

    def __init__(
        self,
        model,
        row_idx: int,
        new_rows: list,
        description: str = "Добавление строки",
    ):
        super().__init__(description)
        self.model = model
        self.row_idx = row_idx
        self.new_rows = new_rows.copy()
        self.idx_list = [row_idx]
        self.old_dtypes = self.model._data.dtypes.to_dict()

    def redo(self) -> None:
        self.model.insert_row(self.row_idx, self.new_rows)

    def undo(self) -> None:
        self.model.remove_rows(self.idx_list)


# region Удаление строк
# =====================

class UndoRedoDeleteRows(QUndoCommand):
    def __init__(self, table: QTableView, rows_idx_list: list[int], description: str = "Удаление строк"):
        super().__init__(description)
        self._table = table
        self._model = cast("DataToPandas", table.model())
        self._rows_idx_list = sorted(set(rows_idx_list))
        # Сохраняем данные
        self._saved_data = self._model._data.iloc[self._rows_idx_list].copy()
        # Сохраняем типы столбцов
        self._old_dtypes = self._model._data.dtypes.to_dict()

    def redo(self) -> None:
        self._model.remove_rows(self._rows_idx_list)

    def undo(self) -> None:
        self._model.insert_rows(self._rows_idx_list, self._saved_data)

# region Удаление столбцов
# ========================
class UndoRedoDeleteColumns(QUndoCommand):
    def __init__(self, table: QTableView, cols_idx_list: list[int], description: str = "Удаление столбцов"):
        super().__init__(description)
        self._table = table
        self._model = cast("DataToPandas", table.model())
        self._cols_idx_list = sorted(set(cols_idx_list))

        # Сохраняем для каждого столбца его (позицию, имя, копию Series с родным dtype)
        self._cols_data_list: list[tuple[int, str, pd.Series]] = []
        for idx in self._cols_idx_list:
            col_name = str(self._model._data.columns[idx])
            col_series = self._model._data.iloc[:, idx].copy()
            self._cols_data_list.append((idx, col_name, col_series))

    def redo(self) -> None:
        self._model.remove_cols(self._cols_idx_list)

    def undo(self) -> None:
        self._model.insert_cols(self._cols_data_list)

# endregion
