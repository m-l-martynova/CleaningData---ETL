import pandas as pd
from views import DialogLoaderCsvView
from cleaning_data import DataToPandas
from PySide6.QtWidgets import (QMessageBox, QTableView, QPlainTextEdit)
#from PySide6.QtCore import Qt
from util_files import clear_df, load_csv_file, CsvConfig
from util_qt import set_equal_interactive_columns
from pathlib import Path

class DialogLoaderCsvController:
    def __init__(self, file_path: str, dialog_view: DialogLoaderCsvView, parent_width: int, csv_config: CsvConfig):
        self.file_path = file_path
        self.view = dialog_view
        self.estimated_width = parent_width
        self.csv_config = csv_config

        # Обработчики кнопок
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)

    def load_csv(self, file_path):
        try:
            self.view.tabData.clear()
            self.view.tabInfo.clear()

            result_load = load_csv_file(file_path, count_rows=30, csv_config=self.csv_config)
            if result_load is None or result_load['df'] is None:
                return QMessageBox.critical(self.view, 'Ошибка', f'Не удалось загрузить первые 30 строк файла:\n{file_path}')
            df = result_load['df']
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
            txt = (
                f'В файле количество строк (приблизительно) = {self.csv_config.rows}, столбцов = {self.csv_config.cols}.\n'
                f'Кодировка: {self.csv_config.encoding}, разделитель: {self.csv_config.separator}'
                )
            ptxt_info.setPlainText(txt)
            self.view.tabInfo.addTab(ptxt_info, 'Информация')

            self.view.tabData.setCurrentIndex(0)
            self.view.tabInfo.setCurrentIndex(0)
        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При загрузке файла CSV произошла ошибка:\n {e}')

    ########################
    # Обработчик кнопки OK #
    ########################
    def on_ok_clicked(self):
        self.view.accept()

    ############################
    # Обработчик кнопки Cancel #
    ############################
    def on_cancel_clicked(self):
        self.view.reject()