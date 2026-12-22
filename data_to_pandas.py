import pandas as pd
import numpy as np

from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex
from PySide6.QtGui import QUndoStack, QColor

from undo_redo import UndoRedoEditCell


# region Модель для QTableView (ИИ Google)
# ========================================

class DataToPandas(QAbstractTableModel):
     # Сигнал для интерфейса: True — маска установлена, False — сброшена
     #maskChanged = Signal(bool)
    def __init__(self,
                 data: pd.DataFrame,
                 undo_stack: QUndoStack | None = None,
                 mask: pd.Series | None = None,
                 parent=None):
        super().__init__(parent)
        self._data = data
        self.undo_stack = undo_stack
        self._mask: pd.Series | None = mask

        # Сигналы
        # Сбрасываем маску при любом редактировании
        self.modelReset.connect(self._clear_mask)
        self.rowsRemoved.connect(self._clear_mask)
        self.rowsInserted.connect(self._clear_mask)
        #self.dataChanged.connect(self._clear_mask)

    @property
    def has_mask(self):
        return self._mask is not None and bool(self._mask.any())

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
        if role == Qt.ItemDataRole.BackgroundRole and self._mask is not None and self._mask.iloc[index.row()]:
                return QColor("#F06464")
        return None

    # Запись в ячейку
    # ===============
    def setData(self, index: QModelIndex, value, role: int = Qt.ItemDataRole.EditRole) -> bool:
        """Записывает новое значение в ячейку DataFrame и обновляет таблицу."""
        if not index.isValid() or role != Qt.ItemDataRole.EditRole:
            return False

        row = index.row()
        col = index.column()

        try:
            converted = self.convert_cell_value(col, value)
        except (ValueError, TypeError, OverflowError):
            # Если ввели некорректное значение (например, текст в дату или число), отменяем запись
            return False

        old_val = self._data.iat[row, col]

        # Защита от пустых записей в стек (если пользователь открыл ячейку и нажал Enter, ничего не меняя)
        old_is_na = pd.isna(old_val)
        new_is_na = pd.isna(converted)
        if old_is_na and new_is_na:
            return False
        if not old_is_na and not new_is_na and old_val == converted:
            return False

        if self.undo_stack is not None:
            # push() автоматически вызовет command.redo(), который и запишет данные
            cmd = UndoRedoEditCell(self, index, old_val, converted)
            self.undo_stack.push(cmd)
        else:
            # Запасной вариант, если модель создана без стека отмены
            self._data.iat[row, col] = converted
            self.dataChanged.emit(index, index, [Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole])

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
                return str(self._data.columns[section])
            if orientation == Qt.Orientation.Vertical:
                return str(self._data.index[section])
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

    # Конвертация данных
    # ===================
    def convert_cell_value(self, col: int, value):
        """Приводит значение к типу столбца DataFrame. Выбрасывает ValueError при ошибке."""
        col_dtype = self._data.dtypes.iloc[col]
        str_val = str(value).strip()
        is_empty = str_val == "" or str_val.lower() in ("nan", "none", "nat", "<na>")
        num_str = str_val.replace(" ", "").replace("\xa0", "").replace(",", ".")

        if pd.api.types.is_integer_dtype(col_dtype):
            if is_empty:
                return pd.NA if isinstance(col_dtype, pd.api.extensions.ExtensionDtype) else 0
            return int(float(num_str))

        if pd.api.types.is_float_dtype(col_dtype):
            return np.nan if is_empty else float(num_str)

        if pd.api.types.is_datetime64_any_dtype(col_dtype):
            return pd.NaT if is_empty else pd.to_datetime(str_val, dayfirst=True, format="mixed")

        if pd.api.types.is_bool_dtype(col_dtype):
            if is_empty or str_val.lower() in ("false", "0", "нет", "no"):
                return False
            if str_val.lower() in ("true", "1", "да", "yes"):
                return True
            raise ValueError("Некорректное логическое значение")

        return np.nan if is_empty else str(value)

    # Перерисовка таблицы при изменении DataFrame
    # ===========================================
    def update_data(self, new_df: pd.DataFrame, mask: pd.Series | None = None) -> None:
        """Полностью заменяет DataFrame модели и обновляет представление."""
        self.beginResetModel()
        self._data = new_df
        self.endResetModel()

    # Добавление строк к конец (для undo-redo)
    # ========================================
    def append_dataframe(self, new_rows_df: pd.DataFrame) -> None:
        """Добавляет строки в конец DataFrame без сброса всей модели."""

        if new_rows_df.empty:
            return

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
            reverted_df = self._data.iloc[:start_row].copy()
            if old_dtypes:
                for col, dtype in old_dtypes.items():
                    if col in reverted_df.columns and reverted_df[col].dtype != dtype:
                        reverted_df[col] = reverted_df[col].astype(dtype)
            self._data = reverted_df
        finally:
            self.endRemoveRows()

    # Пользовательское удаление строк из таблицы
    # ==========================================
    def remove_rows(self, rows_indices: list) -> bool:

        first = rows_indices[0]
        last = rows_indices[-1]

        # Сообщаем представлению, какие строки будут удалены
        self.beginRemoveRows(QModelIndex(), first, last)
        try:
            self._data = self._data.drop(self._data.index[rows_indices]).reset_index(drop=True)
        finally:
            self.endRemoveRows()
        return True

    # Пользовательское удаление колонок из таблицы
    # ============================================
    def remove_cols(self, cols_indices: list) -> bool:
        if not cols_indices:
            return False
        # Фильтруем только существующие индексы (создаем множество {...})
        valid_cols = {c for c in cols_indices if 0 <= c < self.columnCount()}
        if not valid_cols:
            return False

        self.beginResetModel()
        keep_indices = [i for i in range(self.columnCount()) if i not in valid_cols]
        self._data = self._data.iloc[:, keep_indices]
        self.endResetModel()
        return True


    # Получение колонок из таблицы
    # ============================
    def get_columns(self) -> list:
        return self._data.columns.tolist()

    # Очистка модели
    # ==============
    def clear_data(self):
        if self.undo_stack is not None:
            self.undo_stack.clear()
        self.beginResetModel()
        self._data = pd.DataFrame()
        self.endResetModel()

    # Вставка строки по индексу
    # =========================
    def insert_row(self, idx: int, row_data: list) -> bool:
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
        return True

    # Перерисовка после установки маски
    # =================================
    def set_mask(self, mask: pd.Series | None):
        self._mask = mask
        if self.rowCount() > 0 and self.columnCount() > 0:
            self.dataChanged.emit(
                self.index(0, 0),
                self.index(self.rowCount() - 1, self.columnCount() - 1),
                [Qt.ItemDataRole.BackgroundRole]
            )
        # Уведомляем интерфейс о новом состоянии флага
        #self.maskChanged.emit(self.has_mask)

    # Очистка маски и возврат
    # =======================
    def _clear_mask(self):
        if self._mask is not None:
            self._mask = None
            if self.rowCount() > 0 and self.columnCount() > 0:
                self.dataChanged.emit(
                    self.index(0, 0),
                    self.index(self.rowCount() - 1, self.columnCount() - 1),
                    [Qt.ItemDataRole.BackgroundRole]
                )
            # Уведомляем интерфейс, что подсветка исчезла
            #self.maskChanged.emit(False)

    # Обновление маски
    # ================
    def update_mask(self, added_rows: set[int], removed_rows: set[int]):
        changed_rows = added_rows | removed_rows
        if self._mask is None or not changed_rows:
            return
        if added_rows:
            self._mask.iloc[list(added_rows)] = True
        if removed_rows:
            self._mask.iloc[list(removed_rows)] = False

        min_row, max_row = min(changed_rows), max(changed_rows)
        top_left = self.index(min_row, 0)
        bottom_right = self.index(max_row, self.columnCount() - 1)
        self.dataChanged.emit(top_left, bottom_right, [Qt.ItemDataRole.BackgroundRole])


    # endregion
