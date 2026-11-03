# Model для main
import pandas as pd
from PySide6.QtCore import QAbstractTableModel, Qt

class DataToPandas(QAbstractTableModel):
    def __init__(self, data: pd.DataFrame):
        super().__init__()
        self._data = data

    ###########################################
    # Переопределяем методы QAbstractTableModel
    ###########################################

    # Количество строк и колонок
    def rowCount(self, parent=None): return self._data.shape[0]
    def columnCount(self, parent=None): return self._data.shape[1]
    
    # Данные для отрисовки таблицы
    #def data(self, index, role=Qt.ItemDataRole.DisplayRole):
    #    if not index.isValid():
    #        return None
    #    if role == Qt.ItemDataRole.DisplayRole:
    #        value = self._data.iloc[index.row(), index.column()]
    #        return "" if pd.isna(value) else str(value).strip()
    #    return None

    # Данные для отрисовки таблицы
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

        
    # Отрисовка заголовка таблицы
    # (section - целочисленный индекс (номер) строки или столбца, запрашиваемый таблицей)
    def headerData(self, section, orientation, role = Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[section])
            if orientation == Qt.Orientation.Vertical:
                return str(self._data.index[section])
        #return None
        return super().headerData(section, orientation, role)

    #################################################
    # Пользовательские функции
    #################################################

    # Перерисовка таблицы при изменении DataFrame
    def update_data(self, new_df: pd.DataFrame):
        self.beginResetModel()
        self._data = new_df
        self.endResetModel()
    # Пользовательское удаление строк из таблицы
    def remove_rows(self, rows_indices: list):
        self.beginResetModel()
        self._data = self._data.drop(self._data.index[rows_indices]).reset_index(drop=True)
        self.endResetModel()
    
