from main_view import MainView
import pandas as pd
from cleaning_excel import ExcelToPandas
from PySide6.QtWidgets import (QApplication, QMainWindow, QTableView, 
                             QPushButton, QWidget, QFileDialog, QMessageBox, QLabel)

class MainController:
    def __init__(self, model: ExcelToPandas):
        self.model = model
        self.view = MainView()

        self.view.tData.setModel(self.model)
        self.view.btnChoiceFile.clicked.connect(self.load_excel)

    # Загрузка файла Excel
    def load_excel(self):
        file_path, _ = QFileDialog.getOpenFileName(self.view, "Открыть Excel", "", "Excel Files (*.xlsx *.xls)")
        if not file_path:
            return
        try:
            
            df = pd.read_excel(file_path, header=None)
            if df.empty:
                QMessageBox.warning(self, 'Внимание', 'Пустой файл.')
                return
            df = df.dropna(how='all', axis=0)
            df = df.dropna(how='all', axis=1)
            df = df.reset_index(drop=True)
            df.columns = range(df.shape[1])

            self.model.update_data(df)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"При загрузке файла произошла ошибка:\n {e}")

