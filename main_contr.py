from typing import cast
from views import MainView, DialogLoaderView, DialogChoiceSheets
from loader_contr import DialogLoaderController
from choice_sheets_contr import DialogChoiceSheetsController
from cleaning_excel import ExcelToPandas
import pandas as pd
from PySide6.QtWidgets import (QApplication, QMainWindow, QTableView, QCheckBox, QDialog,
                             QPushButton, QWidget, QFileDialog, QMessageBox, QLabel, QHeaderView)
from PySide6.QtCore import Qt
from util_files import get_extension, get_excel_data, load_csv
from util_qt import set_equal_interactive_columns

class MainController:
    def __init__(self, model: ExcelToPandas):
        self.model = model
        self.view = MainView()

        #self.view.tData.setModel(self.model)
        self.view.btnChoiceFile.clicked.connect(self.load_data)


    ################################################
    # Загрузка файла данных (.xlsx, .xls или .csv) #
    ################################################
    def load_data(self):
        file_path, _ = QFileDialog.getOpenFileName(self.view, "Открыть Excel или CSV", "", "(*.xlsx *.xls *.csv)")
        if not file_path:
            return
        
        file_ext = get_extension(file_path)
        try:
            # Если расширение файла - это excel
            if file_ext in (".xlsx", ".xls"):
                sheets = []
                # Если снята галочка Загружать все листы,
                # то показываем диалог с выбором листов
                if not self.view.chbLoadAllSheets.isChecked():
                    dialog_choice_sheets = DialogChoiceSheets(parent=self.view)
                    dialog_choice_sheets_contr = DialogChoiceSheetsController(file_path, dialog_choice_sheets)
                    # Настраиваем автоудаление окна
                    dialog_choice_sheets.finished.connect(dialog_choice_sheets.deleteLater)
                    # Берем результат работы диалога
                    result_dialog = dialog_choice_sheets.exec()
                    if result_dialog == QDialog.DialogCode.Accepted:
                        sheets = dialog_choice_sheets_contr.get_selected_sheets()
                    else:
                        return
                # Создаем окно просмотра первых 30 строк 
                # (чтобы пользователь мог указать заголовки для листов)
                dialog_loader = DialogLoaderView(parent=self.view)
                dialog_loader_contr = DialogLoaderController(file_path, dialog_loader,
                                                            parent_width=self.view.width(), sheets_list = sheets)
                dialog_loader_contr.load_excel()
                # Подгонка ширины диалогового окна по ширине главного окна
                main_size = self.view.geometry()
                dialog_loader_size = dialog_loader.geometry()
                dialog_loader.setGeometry(
                    main_size.x(),          
                    dialog_loader.y(),        
                    main_size.width()-20,      
                    dialog_loader.height() 
                )
                dialog_loader.finished.connect(dialog_loader.deleteLater)
                result_dialog = dialog_loader.exec()
                if result_dialog == QDialog.DialogCode.Accepted:
                    new_headers = dialog_loader_contr.get_new_headers_dict()
                    selected_rows = dialog_loader_contr.get_selected_rows_dict()
                    excel_sheets = get_excel_data(file_path, new_headers, selected_rows)
                    self.view.tabData.clear() 
                    for sheet_name, df in excel_sheets.items():
                        cur_model = ExcelToPandas(df)
                        cur_table = QTableView()
                        cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
                        cur_table.setModel(cur_model)
                        cur_model.update_data(df)
                        # Настройка отображения таблицы
                        header = cur_table.horizontalHeader()
                        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
                        header.setStretchLastSection(True)
                        # На всякий случай гарантируем жирность через CSS (если стили ОС попытаются его перекрыть)
                        cur_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")
                        # Добавляем таблицу на вкладку
                        self.view.tabData.addTab(cur_table, str(sheet_name))
                    # После загрузки данных устанавливаем
                    # первую вкладку
                    self.view.tabData.setCurrentIndex(0) 
                    # Обновляем информацию о пути к файлу
                    self.view.leChoiceFile.setText(file_path)   
                else:
                    return
            elif file_ext == '.csv':
                load_csv(file_path)
        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка", f"При загрузке файла произошла ошибка:\n {e}")

