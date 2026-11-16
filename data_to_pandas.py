# Model для main
import pandas as pd
from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex

class DataToPandas(QAbstractTableModel):
    def __init__(self, data: pd.DataFrame):
        super().__init__()
        self._data = data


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


    #############################################
    # Данные для отрисовки таблицы
    #############################################
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        # Обрабатываем обе роли, чтобы не терять сырые данные
        if role in (Qt.ItemDataRole.DisplayRole, Qt.ItemDataRole.EditRole):
            row = index.row()
            col = index.column()
            val = self._data.iloc[row, col]
            # Если это NaN или None, возвращаем пустую строку
            if pd.isna(val):
                return ""
            return str(val)
        return None


    #############################################
    # Отрисовка заголовка таблицы
    # (section - целочисленный индекс (номер) строки или столбца, запрашиваемый таблицей)
    #############################################
    def headerData(self, section, orientation, role = Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[section])
            if orientation == Qt.Orientation.Vertical:
                return str(self._data.index[section])
        #return None
        return super().headerData(section, orientation, role)

    #############################################
    # Удаление колонок идущих подряд
    # (column индекс стартовой колонки, count - количество, начиная со стартовой)
    #############################################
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

    ############################
    # Перерисовка таблицы при изменении DataFrame
    ############################
    def update_data(self, new_df: pd.DataFrame):
        self.beginResetModel()
        self._data = new_df
        self.endResetModel()

    ############################
    # Пользовательское удаление строк из таблицы
    ############################
    def remove_rows(self, rows_indices: list) -> bool:
        self.beginResetModel()
        self._data = self._data.drop(self._data.index[rows_indices]).reset_index(drop=True)
        self.endResetModel()
        return True

    ############################
    # Пользовательское удаление колонок из таблицы
    ############################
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

    ############################
    # Очистка модели
    ############################
    def clear_data(self):
        self.beginResetModel()
        self._data = pd.DataFrame()
        self.endResetModel()

    ############################
    # Перерисовка талицы для больших файлов
    # Добавляет порцию данных (DataFrame) в конец существующей структуры
    # и уведомляет QTableView для мгновенной отрисовки
    # нужно установить: pip install pandas python-calamine PyQt6
    ############################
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
