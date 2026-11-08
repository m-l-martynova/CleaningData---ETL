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

    # Очистка модели
    def clear_data(self):
        self.beginResetModel()
        self._data = pd.DataFrame()
        self.endResetModel()

    # Перерисовка талицы для больших файлов
    # Добавляет порцию данных (DataFrame) в конец существующей структуры
    # и уведомляет QTableView для мгновенной отрисовки
    # нужно установить: pip install pandas python-calamine PyQt6
    def update_data_chunk(self, chunk_df):
        # Если прилетел пустой чанк, ничего не делаем
        if chunk_df is None or chunk_df.empty:
            return
        
        # 1. Если модель еще пустая, инициализируем ее структуру
        if self._df.empty:
            self.beginResetModel()
            self._df = chunk_df.copy()
            self.endResetModel()
            return

        # 2. Вычисляем индексы строк для Qt (индексация с 0)
        start_row = len(self._df)
        end_row = start_row + len(chunk_df) - 1
        
        # 3. Оповещаем представление (QTableView), что сейчас будут добавлены строки
        self.beginInsertRows(self.index(start_row, 0).parent(), start_row, end_row)
        
        # 4. Объединяем старый DataFrame с новым чанком
        self._df = pd.concat([self._df, chunk_df], ignore_index=True)
        
        # 5. Завершаем добавление строк (Qt обновляет скроллбар и отрисовывает новые строки)
        self.endInsertRows()
    
