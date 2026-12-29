from contextlib import suppress
import math

import pandas as pd
import numpy as np
from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex, Slot
from PySide6.QtGui import QUndoStack, QColor, QBrush

from core.undo_redo import UndoRedoEditCell

# Группирует список индексов строк по кортежам диапазонов
def _group_sequence(idx_list: list[int]) -> list[tuple[int, int]]:
    """Группирует отсортированные индексы в диапазоны (first, last): [1, 2, 5] -> [(1, 2), (5, 5)]."""
    if not idx_list:
        return []
    ranges = []
    start = end = idx_list[0]
    for idx in idx_list[1:]:
        if idx == end + 1:
            end = idx
        else:
            ranges.append((start, end))
            start = end = idx
    ranges.append((start, end))
    return ranges

# region Модель для QTableView (в основном ИИ Google)
# ===================================================

class DataToPandas(QAbstractTableModel):
    def __init__(self,
                 data: pd.DataFrame,
                 undo_stack: QUndoStack | None = None,
                 mask: pd.Series | None = None,
                 parent=None):
        super().__init__(parent)
        self._data = data
        self.undo_stack = undo_stack
        # Множество выделенных колонок
        self.selected_cols: set[int] = set()
        # Цвет выделенных колонок
        self._highlight_brush = QBrush(QColor("#e09a17"))
        # Флаг - выделение колонок
        self.fl_selected_cols = False

# endregion

    # region Переопределяем методы
    # ============================

    # Количество строк и колонок
    # ==========================
    def rowCount(self, parent=None):
        return self._data.shape[0]

    def columnCount(self, parent=None):
        return self._data.shape[1]

    # Данные для отрисовки таблицы
    # ============================
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole):
            val = self._data.iat[index.row(), index.column()]
            if pd.isna(val):
                return ""
            # Форматируем Timestamp в привычный российский формат без "00:00:00"
            if isinstance(val, pd.Timestamp):
                if val.hour == 0 and val.minute == 0 and val.second == 0:
                    return val.strftime("%d.%m.%Y")
                return val.strftime("%d.%m.%Y %H:%M:%S")
            return str(val)

        if role == Qt.ItemDataRole.BackgroundRole:
                return self._highlight_brush if index.column() in self.selected_cols else None

    # Запись в ячейку через undo-redo
    # ===============================
    def setData(self, index: QModelIndex, value, role: int = Qt.ItemDataRole.EditRole) -> bool:
        """Записывает новое значение в ячейку DataFrame и обновляет таблицу."""
        if not index.isValid() or role != Qt.ItemDataRole.EditRole:
            return False

        row = index.row()
        col = index.column()

        try:
            converted = self.convert_cell_value(col, value)
        except (ValueError, TypeError, OverflowError):
            return False

        old_val = self._data.iat[row, col]

        # Защита от пустых записей в стек
        old_is_na = bool(pd.isna(old_val))
        new_is_na = bool(pd.isna(converted))
        if old_is_na and new_is_na:
            return False
        if not old_is_na and not new_is_na and old_val == converted:
            return False

        if self.undo_stack is not None:
            # Передаем row и col (int), а не QModelIndex!
            cmd = UndoRedoEditCell(self, row, col, old_val, converted)
            self.undo_stack.push(cmd)
        else:
            self.set_cell_value_direct(row, col, converted)

        return True

    # Чтобы ячейка открывалась для ввода
    # ==================================
    def flags(self, index):
        if not index.isValid():
            return Qt.ItemFlag.NoItemFlags
        # Добавляем флаг возможности редактирования
        return super().flags(index) | Qt.ItemFlag.ItemIsEditable

    # Отрисовка заголовка таблицы
    # ===========================
    def headerData(self, section, orientation, role = Qt.ItemDataRole.DisplayRole):
        """section - целочисленный индекс (номер) строки или столбца, запрашиваемый таблицей."""
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                # Защита от выхода за границы при удалении/обновлении столбцов
                if 0 <= section < len(self._data.columns):
                    return str(self._data.columns[section])
                return None
            if orientation == Qt.Orientation.Vertical:
                if 0 <= section < len(self._data):
                    return str(section + 1)
                return None
        return super().headerData(section, orientation, role)


    # endregion

    # Удаление колонок идущих подряд
    # ==============================
    def removeColumns(self, column: int, count: int, parent: QModelIndex | None = None) -> bool:
        """column индекс стартовой колонки, count - количество, начиная со стартовой."""

        parent = parent or QModelIndex()
        # Проверяем только границы DataFrame (убираем проверку if not self._headers)
        if column < 0 or count <= 0 or column + count > self.columnCount():
            return False

        self.beginRemoveColumns(parent, column, column + count - 1)
        # Удаляем строго по позиционным индексам (безопасно при дубликатах имен в шапке)
        keep_indices = [
                        i for i in range(self.columnCount()) if not (column <= i < column + count)
                        ]
        self._data = self._data.iloc[:, keep_indices]
        self.endRemoveColumns()
        return True

    # endregion

    # region Пользовательские функции
    # ===============================
    # endregion

    # region Разное
    # =============

    # Получение колонок из таблицы
    # ============================
    def get_columns(self) -> list:
        return self._data.columns.tolist()

    # Конвертация данных
    # ===================
    def convert_cell_value(self, col: int, value):
        """Приводит значение к типу столбца DataFrame. Выбрасывает ValueError при ошибке."""
        col_dtype = self._data.dtypes.iloc[col]
        str_val = '' if value is None else str(value).strip()
        is_empty = str_val == "" or str_val.lower() in ("nan", "none", "nat", "<na>")
        num_str = str_val.replace(" ", "").replace("\xa0", "").replace(",", ".")

        if pd.api.types.is_bool_dtype(col_dtype):
            if is_empty:
                return pd.NA if isinstance(col_dtype, pd.api.extensions.ExtensionDtype) else False
            if str_val.lower() in ("false", "0", "нет", "no"):
                return False
            if str_val.lower() in ("true", "1", "да", "yes"):
                return True
            raise ValueError("Некорректное логическое значение")

        if pd.api.types.is_integer_dtype(col_dtype):
            if is_empty:
                return pd.NA if isinstance(col_dtype, pd.api.extensions.ExtensionDtype) else 0
            val_float = float(num_str)
            if not math.isfinite(val_float) or not val_float.is_integer():
                raise ValueError("Ожидается целое число")
            return int(val_float)

        if pd.api.types.is_float_dtype(col_dtype):
            if is_empty:
                return np.nan
            val_float = float(num_str)
            if not math.isfinite(val_float):
                raise ValueError("Ожидается конечное число")
            return val_float

        if pd.api.types.is_datetime64_any_dtype(col_dtype):
            return pd.NaT if is_empty else pd.to_datetime(str_val, dayfirst=True, format="mixed")

        return pd.NA if is_empty else str_val

    # Запись в ячейку напрямую для setData
    # =====================================
    def set_cell_value_direct(self, row: int, col: int, val) -> None:
        """Прямая запись значения (используется внутри UndoRedoEditCell.redo/undo)."""
        try:
            self._data.iat[row, col] = val
        except (TypeError, ValueError):
            # Если тип столбца (например, int64) не принимает новое значение (float или None),
            # приводим столбец к object и повторяем запись
            col_name = self._data.columns[col]
            self._data[col_name] = self._data[col_name].astype(object)
            self._data.iat[row, col] = val

        idx = self.index(row, col)
        self.dataChanged.emit(idx, idx, [Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole])

    # Перерисовка таблицы при изменении DataFrame
    # ===========================================
    def update_data(self, new_df: pd.DataFrame) -> None:
        """Полностью заменяет DataFrame модели и обновляет представление."""
        self.beginResetModel()
        self._data = new_df
        self.endResetModel()

    # Восстановление типов данных столбцов
    # ====================================
    def _restore_dtypes(self, old_dtypes: dict) -> None:
        """Безопасно восстанавливает типы столбцов без падения при некорректных данных."""
        for col, dtype in old_dtypes.items():
            if col not in self._data.columns or self._data[col].dtype == dtype:
                continue

            try:
                self._data[col] = self._data[col].astype(dtype)
            except (ValueError, TypeError, pd.errors.IntCastingNaNError):
                if pd.api.types.is_integer_dtype(dtype):
                    with suppress(ValueError, TypeError):
                        self._data[col] = self._data[col].astype("Int64")

    # Очистка модели
    # ==============
    def clear_data(self):
        if self.undo_stack is not None:
            self.undo_stack.clear()

        self.beginResetModel()
        self._data = pd.DataFrame()
        self.endResetModel()

    # Обработчик выделения колонок
    # ============================
    @Slot(int)
    def toggle_column_selection(self, col: int) -> None:
        """Ловит сигнал клика по горизонтальному заголовку"""
        if not self.fl_selected_cols:
            return

        if col in self.selected_cols:
            self.selected_cols.remove(col)
        else:
            self.selected_cols.add(col)
        # Перерисовываем только этот столбец (мгновенно)
        top_left = self.index(0, col)
        bottom_right = self.index(self.rowCount() - 1, col)
        self.dataChanged.emit(top_left, bottom_right, [Qt.ItemDataRole.BackgroundRole])

    # Очистка выделения колонок
    # =========================
    def clear_selection_cols(self):
        if not self.selected_cols:
            return
        self.selected_cols.clear()
        top_left = self.index(0,0)
        bottom_right = self.index(self.rowCount()-1, self.columnCount()-1)
        self.dataChanged.emit(top_left, bottom_right, [Qt.ItemDataRole.BackgroundRole])

    # endregion

    # region Удаление
    # ===============

    # Удаление строк в конце (undo-redo)
    # ==================================
    def remove_rows_from(self, start_row: int, old_dtypes: dict | None = None) -> None:
        """Удаляет все строки начиная с start_row до конца таблицы."""
        total_rows = len(self._data)
        if start_row >= total_rows:
            return

        first = start_row
        last = total_rows - 1

        # Сообщаем представлению, какие строки будут удалены
        self.beginRemoveRows(QModelIndex(), first, last)
        try:
            self._data = self._data.iloc[:start_row].copy()
            if old_dtypes:
                self._restore_dtypes(old_dtypes)
        finally:
            self.endRemoveRows()

    # Удаление строк из таблицы
    # =========================
    def remove_rows(self, rows_idx_list: list[int], old_types: dict | None = None) -> bool:
        """Удаляет произвольные строки по списку их порядковых номеров."""
        if not rows_idx_list:
            return False
        sorted_idx_list = sorted(set(rows_idx_list))
        idx_list = _group_sequence(sorted_idx_list)

        # Идем с конца, чтобы удаление нижних строк не сдвигало индексы верхних
        for first, last in idx_list[::-1]:
            self.beginRemoveRows(QModelIndex(), first, last)
            try:
                self._data = self._data.drop(self._data.index[first : last + 1])
            finally:
                self.endRemoveRows()
        if old_types:
            self._restore_dtypes(old_types)
        return True

    # Удаление колонок из таблицы
    # ===========================
    def remove_cols(self, cols_idx_list: list) -> bool:
        if not cols_idx_list:
            return False
        # Фильтруем только существующие индексы (создаем множество {...})
        valid_del_cols = {c for c in cols_idx_list if 0 <= c < self.columnCount()}
        if not valid_del_cols:
            return False
        # Разбиваем на интервалы
        ranges = _group_sequence(sorted(valid_del_cols))
        self.selected_cols.clear()
        # Идем в обратном порядке, т.к. при удалении индексы сдвигаются
        for first, last in reversed(ranges):
            self.beginRemoveColumns(QModelIndex(), first, last)
            try:
                keep_cols = [i for i in range(self._data.shape[1]) if not (first <= i <= last)]
                self._data = self._data.iloc[:, keep_cols]
            finally:
                self.endRemoveColumns()
        return True

    # endregion

    # region Вставка
    # ==============

    # Вставка колонок по позициям
    # ===========================
    def insert_cols(self, cols_data_list: list[tuple[int, str, pd.Series]]) -> bool:
        """Восстанавливает столбцы на прежние позиции (для Undo)."""
        if not cols_data_list:
            return False

        # Сортируем по возрастанию позиции, чтобы вставка левых столбцов не сдвигала правые
        for col_idx, col_name, col_series in sorted(cols_data_list, key=lambda x: x[0]):
            # Защита на случай, если удаляли самые правые столбцы
            safe_idx = min(col_idx, self._data.shape[1])
            self.beginInsertColumns(QModelIndex(), safe_idx, safe_idx)
            try:
                # Защита на случай, если в таблице уже есть колонка с таким же именем (allow_duplicates=True)
                self._data.insert(col_idx, col_name, col_series, allow_duplicates=True)
            finally:
                self.endInsertColumns()
        return True

    # Добавление строк к конец (для undo-redo)
    # ========================================
    def append_dataframe(self, new_rows_df: pd.DataFrame, old_types: dict | None = None) -> bool:
        """Добавляет строки в конец DataFrame без сброса всей модели."""
        if new_rows_df.empty:
            return False

        first = len(self._data)
        last = first + len(new_rows_df) - 1

        # Сообщаем представлению (QTableView), какие именно индексы появятся
        self.beginInsertRows(QModelIndex(), first, last)
        try:
            rows_to_add = new_rows_df.copy()
            rows_to_add.columns = self._data.columns[:len(rows_to_add.columns)]
            self._data = pd.concat([self._data, rows_to_add], ignore_index=True)
        finally:
            self.endInsertRows()

        if old_types:
            self._restore_dtypes(old_types)
        return True


    # Вставка строки по индексу
    # =========================
    def insert_row(self, idx: int, row_data: list, old_types: dict | None = None) -> bool:
        if idx < 0 or idx > self.rowCount() or not row_data:
            return False

        self.beginInsertRows(QModelIndex(), idx, idx)
        try:
            new_row = pd.DataFrame([row_data], columns=self._data.columns)
            top_data = self._data.iloc[:idx]
            bottom_data = self._data.iloc[idx:]
            self._data = pd.concat([top_data, new_row, bottom_data], ignore_index=True)
        finally:
            self.endInsertRows()

        if old_types:
            self._restore_dtypes(old_types)
        return True

    # Вставка строк по старым индексам
    # ================================
    def insert_rows(self, rows_idx_list: list[int], rows_df: pd.DataFrame, old_types: dict | None = None) -> bool:
        """Восстанавливает строки на указанные позиции (для Undo)."""
        if not rows_idx_list or rows_df.empty:
            return False

        offset = 0
        # Идем с начала, так как после вставки верхних строк нижние позиции сдвигаются на их место
        for first, last in _group_sequence(rows_idx_list):
            count = last - first + 1
            chunk = rows_df.iloc[offset : offset + count]
            # Пересчитываем смещение
            offset = offset + count

            self.beginInsertRows(QModelIndex(), first, last)
            try:
                top = self._data.iloc[:first]
                bottom = self._data.iloc[first:]
                self._data = pd.concat([top, chunk, bottom], ignore_index=True)
            finally:
                self.endInsertRows()

        if old_types:
            self._restore_dtypes(old_types)
        return True

    # endregion
