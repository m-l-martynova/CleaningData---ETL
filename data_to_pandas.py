import pandas as pd
import numpy as np
from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex
from PySide6.QtGui import QUndoStack
from undo_redo import UndoRedoEditCell

################################################
################################################
# Кастомный класс модели для таблиц QTableView #
################################################
################################################
class DataToPandas(QAbstractTableModel):
    def __init__(self, data: pd.DataFrame, undo_stack: QUndoStack | None = None, parent=None):
        super().__init__()
        self._data = data
        self.undo_stack = undo_stack


    #############################################
    #############################################
    # Переопределяем методы QAbstractTableModel #
    #############################################
    #############################################

    #############################################
    # Количество строк и колонок
    #############################################
    def rowCount(self, parent=None):
        return self._data.shape[0]
    def columnCount(self, parent=None):
        return self._data.shape[1]

    # Данные для отрисовки таблицы
    #def data(self, index, role=Qt.ItemDataRole.DisplayRole):
    #    if not index.isValid():
    #        return None
    #    if role == Qt.ItemDataRole.DisplayRole:
    #        value = self._data.iloc[index.row(), index.column()]
    #        return "" if pd.isna(value) else str(value).strip()
    #    return None


    ################################
    # Данные для отрисовки таблицы #
    ################################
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
        return None

    ####################################################################
    # Записывает новое значение в ячейку DataFrame и обновляет таблицу #
    # с учётом типа столбца и пустых значений                          #
    ####################################################################
    def setData(self, index: QModelIndex, value, role: int = Qt.ItemDataRole.EditRole) -> bool:
        if not index.isValid() or role != Qt.ItemDataRole.EditRole:
            return False
        row = index.row()
        col = index.column()
        col_dtype = self._data.dtypes.iloc[col]
        str_val = str(value).strip()
        is_empty = str_val == "" or str_val.lower() in ("nan", "none", "nat", "<na>")
        try:
            # Целые числа (int64, Int64 и т.д.)
            if pd.api.types.is_integer_dtype(col_dtype):
                if is_empty:
                    # Стандартный numpy int64 не умеет хранить NaN, поэтому используем 0
                    # (если nullable Int64, можно записать pd.NA)
                    converted = pd.NA if isinstance(col_dtype, pd.Int64Dtype) else 0
                else:
                    converted = int(float(str_val.replace(",", ".")))
            # Дробные числа (float64 и т.д.)
            elif pd.api.types.is_float_dtype(col_dtype):
                converted = np.nan if is_empty else float(str_val.replace(" ", "").replace(",", "."))
            # Даты и время (datetime64)
            elif pd.api.types.is_datetime64_any_dtype(col_dtype):
                converted = pd.NaT if is_empty else pd.to_datetime(str_val, dayfirst=True, format="mixed")
            # Логический тип (bool)
            elif pd.api.types.is_bool_dtype(col_dtype):
                if is_empty:
                    converted = False
                elif str_val.lower() in ("true", "1", "да", "yes"):
                    converted = True
                elif str_val.lower() in ("false", "0", "нет", "no"):
                    converted = False
                else:
                    return False
            # Текст / object / string
            else:
                converted = np.nan if is_empty else str(value)
        except (ValueError, TypeError):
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


    ######################################
    # Чтобы ячейка открывалась для ввода #
    ######################################
    def flags(self, index):
        if not index.isValid():
            return Qt.ItemFlag.NoItemFlags
        # Добавляем флаг возможности редактирования
        return super().flags(index) | Qt.ItemFlag.ItemIsEditable


    #######################################################################################
    # Отрисовка заголовка таблицы                                                         #
    # (section - целочисленный индекс (номер) строки или столбца, запрашиваемый таблицей) #
    #######################################################################################
    def headerData(self, section, orientation, role = Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[section])
            if orientation == Qt.Orientation.Vertical:
                return str(self._data.index[section])
        #return None
        return super().headerData(section, orientation, role)

    ###############################################################################
    # Удаление колонок идущих подряд                                              #
    # (column индекс стартовой колонки, count - количество, начиная со стартовой) #
    ###############################################################################
    def removeColumns(self, column: int, count: int, parent=QModelIndex()) -> bool:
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


    ############################
    ############################
    # Пользовательские функции #
    ############################
    ############################

    ###############################################
    # Перерисовка таблицы при изменении DataFrame #
    ###############################################
    def update_data(self, new_df: pd.DataFrame):
        self.beginResetModel()
        self._data = new_df
        self.endResetModel()

    ##############################################
    # Пользовательское удаление строк из таблицы #
    ##############################################
    def remove_rows(self, rows_indices: list) -> bool:
        self.beginResetModel()
        self._data = self._data.drop(self._data.index[rows_indices]).reset_index(drop=True)
        self.endResetModel()
        return True

    ################################################
    # Пользовательское удаление колонок из таблицы #
    ################################################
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


    ###############################
    # Получить колонки из таблицы #
    ###############################
    def get_columns(self) -> list:
        return self._data.columns.tolist()

    ##################
    # Очистка модели #
    ##################
    def clear_data(self):
        self.beginResetModel()
        self._data = pd.DataFrame()
        self.endResetModel()

    ######################################################################
    # Перерисовка талицы для больших файлов (сейчас не используется)     #
    # Добавляет порцию данных (DataFrame) в конец существующей структуры #
    # и уведомляет QTableView для мгновенной отрисовки                   #
    # нужно установить: pip install pandas python-calamine PyQt6         #
    ######################################################################
    def update_data_chunk(self, chunk_df):
        # Если прилетел пустой чанк, ничего не делаем
        if chunk_df is None or chunk_df.empty:
            return
        # Если модель еще пустая, инициализируем ее структуру
        if self._df.empty:
            self.beginResetModel()
            self._df = chunk_df.copy()
            self.endResetModel()
            return
        # Вычисляем индексы строк для Qt (индексация с 0)
        start_row = len(self._df)
        end_row = start_row + len(chunk_df) - 1
        # Оповещаем представление (QTableView), что сейчас будут добавлены строки
        self.beginInsertRows(self.index(start_row, 0).parent(), start_row, end_row)
        # Объединяем старый DataFrame с новым чанком
        self._df = pd.concat([self._df, chunk_df], ignore_index=True)
        # Завершаем добавление строк (Qt обновляет скроллбар и отрисовывает новые строки)
        self.endInsertRows()
