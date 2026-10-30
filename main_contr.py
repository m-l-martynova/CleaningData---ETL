from views import MainView, DialogLoaderView
from loader_contr import DialogLoaderController
import pandas as pd
from cleaning_excel import ExcelToPandas
from PySide6.QtWidgets import (QApplication, QMainWindow, QTableView, 
                             QPushButton, QWidget, QFileDialog, QMessageBox, QLabel, QHeaderView)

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
            dialog_loader = DialogLoaderView(parent=self.view)
            dialog_loader_contr = DialogLoaderController(file_path, self.view.width(), dialog_loader)
            dialog_loader_contr.load_excel()
            # Подгонка ширины диалогового окна по ширине главного окна
            main_size = self.view.geometry()
            dialog_loader_size = dialog_loader.geometry()
            dialog_loader.setGeometry(
                main_size.x(),          
                dialog_loader.y(),        
                main_size.width(),      
                dialog_loader.height() 
            )

            if dialog_loader.exec() == DialogLoaderView.accepted:
                pass
            else:
                return
        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка", f"При загрузке файла произошла ошибка:\n {e}")

