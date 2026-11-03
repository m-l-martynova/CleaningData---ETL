import pandas as pd
from views import DialogLoaderCsvView
from cleaning_data import DataToPandas
from PySide6.QtWidgets import (QMessageBox, QTableView, QPlainTextEdit)
#from PySide6.QtCore import Qt
from util_files import clear_df, get_csv_info
from util_qt import set_equal_interactive_columns
from pathlib import Path

class DialogLoaderCsvController:
    def __init__(self, file_path: str, dialog_view: DialogLoaderCsvView, parent_width: int):
        self.file_path = file_path
        self.view = dialog_view
        self.estimated_width = parent_width
        self.file_info : dict = {}

    def load_csv(self, file_path):
        try:
            self.view.tabData.clear()
            self.view.tabInfo.clear()
            
            # Анализируем файл
            self.file_info = get_csv_info(file_path)
            if file_info["status"] == "success":
                pass
            else:
                return False

            df = pd.read_csv(file_path, sep=',', encoding='utf-8', nrows=30)
            df = clear_df(df)
            model = DataToPandas(df)
            table = QTableView()
            table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
            table.setModel(model)
            model.update_data(df)
            
            # Подбор ширины колонок текущей таблицы
            w = self.estimated_width - self.view.frRight.minimumWidth()
            set_equal_interactive_columns(table, df.shape[1], w)
            
            file_name = Path(file_path).name
            self.view.tabData.addTab(table, file_name)

            # Создание закладки для информации 
            ptxt_info = QPlainTextEdit()
            ptxt_info.setReadOnly(True)
            ptxt_info.setStyleSheet("background-color: transparent; border: none;")
            self.view.tabInfo.addTab(ptxt_info, 'Информация')

            self.view.tabData.setCurrentIndex(0)
            self.view.tabInfo.setCurrentIndex(0)
        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При загрузке файла CSV произошла ошибка:\n {e}')

