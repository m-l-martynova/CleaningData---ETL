from views import MainView, DialogLoaderView, DialogChoiceSheets
from loader_contr import DialogLoaderController
from choice_sheets_contr import DialogChoiceSheetsController
import pandas as pd
from cleaning_excel import ExcelToPandas
from PySide6.QtWidgets import (QApplication, QMainWindow, QTableView, QCheckBox,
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
            # Если снята галочка Загружать все листы
            if self.view.chbLoadAllSheets.isChecked() == False:
                dialog_choice_sheets = DialogChoiceSheets(parent=self.view)
                dialog_choice_sheets_contr = DialogChoiceSheetsController(file_path, dialog_choice_sheets)
                if dialog_choice_sheets.exec() == DialogChoiceSheets.accepted:
                    pass
                else:
                    return
            dialog_loader = DialogLoaderView(parent=self.view)
            dialog_loader_contr = DialogLoaderController(file_path, 
                                                         parent_width=self.view.width(), 
                                                         dialog_view=dialog_loader)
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

