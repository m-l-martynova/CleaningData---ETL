import pandas as pd
from PySide6.QtWidgets import QPlainTextEdit
from PySide6.QtGui import QUndoCommand
from PySide6.QtCore import Qt, QModelIndex


#####################################################
# Отмена редактирования строки в таблице QTableView #
#####################################################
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


#####################################################
# Отмена редактирования ячейки в таблице QTableView #
#####################################################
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


################################################################
# Отмена добавления строк в таблицу QTableView через pd.concat #
################################################################
class UndoRedoAddRows(QUndoCommand):
    def __init__(
        self,
        model,
        new_rows_df: pd.DataFrame,
        description: str = "Добавление строк",
        info_widget: QPlainTextEdit | None = None,
    ):
        super().__init__(description)
        self.model = model
        self.new_rows_df = new_rows_df.copy()
        self.info_widget = info_widget

        current_df = self.model._data
        self.start_row = len(current_df)
        self.old_dtypes = current_df.dtypes.to_dict()

    # Выполняется при первом добавлении строк и при нажатии Повторить
    def redo(self) -> None:
        current_df = self.model._data
        new_rows = self.new_rows_df.copy()
        new_rows.columns = current_df.columns[:len(new_rows.columns)]

        updated_df = pd.concat([current_df, new_rows], ignore_index=True)
        self.model.update_data(updated_df)

        if self.info_widget is not None:
            new_r, new_c = updated_df.shape[0], updated_df.shape[1]
            self.info_widget.appendPlainText(
                f"После исправления битых строк добавлено строк: {len(self.new_rows_df)}.\n"
                f"Количество строк: {new_r}, колонок: {new_c}."
            )

    # Выполняется при нажатии Отменить
    def undo(self) -> None:
        current_df = self.model._data
        reverted_df = current_df.iloc[:self.start_row].copy()

        for col, dtype in self.old_dtypes.items():
            if col in reverted_df.columns and reverted_df[col].dtype != dtype:
                reverted_df[col] = reverted_df[col].astype(dtype)

        self.model.update_data(reverted_df)

        if self.info_widget is not None:
            new_r, new_c = reverted_df.shape[0], reverted_df.shape[1]
            self.info_widget.appendPlainText(
                f"Отменено добавление битых строк: {len(self.new_rows_df)}.\n"
                f"Количество строк: {new_r}, колонок: {new_c}."
            )
