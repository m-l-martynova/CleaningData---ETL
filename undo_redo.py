from typing import Any

import pandas as pd
import numpy as np
from PySide6.QtGui import QUndoCommand
from PySide6.QtCore import Qt


# Классы для очереди undo-redo (в основном ИИ Google)
# ===================================================

# region Редактирование для строки
# ================================

class UndoRedoEditRow(QUndoCommand):
    """ Отмена редактирования строки в таблице QTableView."""

    def __init__(self, model, row: int, old_values: list, new_values: list):
        super().__init__(f"Редактирование строки {row}")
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
        super().__init__(f"Редактирование ячейки ({row}, {col})")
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
    def __init__(self, model, rows_idx_list: list[int], description: str = "Удаление строк"):
        super().__init__(description)
        self.model = model
        self._rows_idx_list = sorted(set(rows_idx_list))
        # Сохраняем данные
        self._saved_data = self.model._data.iloc[self._rows_idx_list].copy()
        # Сохраняем типы столбцов
        self._old_dtypes = self.model._data.dtypes.to_dict()

    def redo(self) -> None:
        self.model.remove_rows(self._rows_idx_list)

    def undo(self) -> None:
        self.model.insert_rows(self._rows_idx_list, self._saved_data)

# region Удаление столбцов
# ========================

class UndoRedoDeleteColumns(QUndoCommand):
    def __init__(self, model, cols_idx_list: list[int], description: str = "Удаление столбцов"):
        super().__init__(description)
        self.model = model
        self._cols_idx_list = sorted(set(cols_idx_list))

        # Сохраняем для каждого столбца его (позицию, имя, копию Series с родным dtype)
        self._cols_data_list: list[tuple[int, str, pd.Series]] = []
        for idx in self._cols_idx_list:
            col_name = str(self.model._data.columns[idx])
            col_series = self.model._data.iloc[:, idx].copy()
            self._cols_data_list.append((idx, col_name, col_series))

    def redo(self) -> None:
        self.model.remove_cols(self._cols_idx_list)

    def undo(self) -> None:
        self.model.insert_cols(self._cols_data_list)

# region Обновление ячеек
# =======================

class UndoRedoUpdateCellsScalar(QUndoCommand):
    def __init__(self, model, cells_idx_list: list[tuple[int, int, Any]], new_val, description: str = "Перезапись ячеек"):
        super().__init__(description)
        self.model = model
        self.cells_idx_list = cells_idx_list.copy()
        self.new_val = new_val

    def redo(self):
        for row, col, _ in self.cells_idx_list:
            self._apply_value(row, col, self.new_val)

    def undo(self):
        for row, col, old_val in self.cells_idx_list:
            self._apply_value(row, col, old_val)

    def _apply_value(self, row, col, val):
        # Если val уже готовый пропуск (при undo), оставляем как есть, иначе конвертируем по типу столбца
        converted = val if pd.isna(val) else self.model.convert_cell_value(col, val)
        self.model._data.iat[row, col] = converted
        idx = self.model.index(row, col)
        self.model.dataChanged.emit(
            idx, idx, [Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole]
        )

# region Вставка колонки категории
# ================================

class UndoRedoInsertColumnCategory(QUndoCommand):
    """Отмена вставки колонки на позицию Категория в таблицу QTableView."""

    def __init__(
        self,
        model,
        col_idx: int,
        col_name: str,
        description: str = "Добавление колонки «Категория»",
    ):
        super().__init__(description)
        self.model = model
        self.col_idx = col_idx
        self.col_name = col_name
        self.rows_del_list = []


    def redo(self) -> None:
        df = self.model._data.copy()
        others_cols = [c for c in df.columns if c != self.col_name]
        # В выбранной колонке есть текст
        col_not_empty = df[self.col_name].notna() & (df[self.col_name].astype(str).str.strip() != '')
        # В остальных колонках текста нет
        others_empty = df[others_cols].isna().all(axis=1) if others_cols else True
        # Маска строк с категориями
        rows_category = col_not_empty & others_empty
        # Сохраняем список кортежей (позиция строки, метка индекса, значение)
        pos_list = np.flatnonzero(rows_category.to_numpy())
        idxs_list = df.index[pos_list].tolist()
        vals_list = df[self.col_name].iloc[pos_list].tolist()
        self.rows_del_list = list(zip(pos_list, idxs_list, vals_list))
        # Данные для новой колонки
        new_series = df[self.col_name].where(rows_category).ffill()
        df.insert(self.col_idx, column='Категория', value=new_series)
        df = df[~rows_category]
        self.model.update_data(df)

    def undo(self) -> None:
        df = self.model._data.copy()
        df = df.drop(columns=['Категория'])
        if not self.rows_del_list:
            self.model.update_data(df)
            return

        pos_list, idxs_list, vals_list = zip(*self.rows_del_list)
        df_restored = pd.DataFrame(index=list(idxs_list), columns=df.columns).astype(df.dtypes)
        df_restored[self.col_name] = list(vals_list)

        df_concat = pd.concat([df, df_restored])
        # Количество строк в df до отмены (когда категории были в отдельной колонке)
        count_df = len(df)
        # Вычисляем новый порядок строк: куда вставить строки из хвоста df_union
        # np.insert(куда_вставляем, индексы_вставки (через вычитание индексов (конец-исходное)), что_вставляем - через range(start, stop) )
        order = np.insert(np.arange(count_df), np.array(pos_list) - np.arange(len(pos_list)), np.arange(count_df, count_df + len(pos_list)))
        df = df_concat.iloc[order]

        self.model.update_data(df)


# region Заполнить пустоты предыдущим
# ===================================

class UndoRedoFfill(QUndoCommand):
    """Отмена заполнения пустот ячеек предыдущим значением."""

    def __init__(
        self,
        model,
        cols_list: list[str],
        description: str = "Заполнение пустот предыдущим значением",
    ):
        super().__init__(description)
        self.model = model
        self.cols_list = sorted(cols_list)
        # Координаты пустых ячеек - кортеж из двух массивов np.array (номера строк, номера столбцов)
        self.na_coords = (np.array([], dtype=int), np.array([], dtype=int))

    def redo(self) -> None:
        df = self.model._data.copy()
        mask_isna = df[self.cols_list].isna().to_numpy()
        # Получаем одномерные массивы, где маска True (для строк - реальные номера, для колонок - внутри выделенных колонок)
        row_pos, col_sub_pos = np.nonzero(mask_isna)
        # Получаем номера выделенных колонок
        cols_idx_list = df.columns.get_indexer(self.cols_list)
        # Получаем реальные номера колонок где маска True (т.е. пустых)
        col_pos = cols_idx_list[col_sub_pos]
        self.na_coords = (row_pos, col_pos)

        df[self.cols_list] = df[self.cols_list].ffill()
        self.model.update_data(df)

    def undo(self) -> None:
        df = self.model._data.copy()
        row_pos, col_pos = self.na_coords

        # Возвращаем пропуски на место с учетом типов данных
        for col_idx in np.unique(col_pos):
            # Выбираем все строки в колонке
            rows_in_col = row_pos[col_pos == col_idx]
            col_dtype = df.dtypes.iloc[col_idx]
            na_val = pd.NaT if pd.api.types.is_datetime64_any_dtype(col_dtype) else (
                np.nan if pd.api.types.is_float_dtype(col_dtype) else pd.NA
            )
            df.iloc[rows_in_col, col_idx] = na_val

        self.model.update_data(df)

# endregion
