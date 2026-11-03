from typing import cast
from views import MainView, DialogLoaderExcelView, DialogLoaderCsvView, DialogChoiceSheets
from loader_excel_contr import DialogLoaderExcelController
from loader_csv_contr import DialogLoaderCsvController
from choice_sheets_contr import DialogChoiceSheetsController
from cleaning_data import DataToPandas
import pandas as pd
from PySide6.QtWidgets import (QApplication, QMainWindow, QTableView, QCheckBox, QDialog,
                             QPushButton, QWidget, QFileDialog, QMessageBox, QLabel, QHeaderView)
from PySide6.QtCore import Qt
from util_files import get_extension, get_excel_data, get_csv_info
from util_qt import set_equal_interactive_columns

class MainController:
    def __init__(self, model: DataToPandas):
        self.model = model
        self.view = MainView()

        # Обработчик кнопки Выберите файл
        self.view.btnChoiceFile.clicked.connect(self.load_data)


    ################################################
    # Загрузка файла данных (.xlsx, .xls или .csv) #
    ################################################
    def load_data(self):
        # Подгонка ширины диалогового окна предпросмотра Excel
        # по ширине главного окна
        def customize_window_size(dialog_view: QDialog):
            main_size = self.view.geometry()
            dialog_loader_size = dialog_view.geometry()
            dialog_view.setGeometry(
                main_size.x(),          
                dialog_view.y(),        
                main_size.width()-20,      
                dialog_view.height() 
            )


        # Определяем тип файла
        type_file_dict = {'Excel': '(*.xlsx *.xls)', 'CSV': '(*.csv)'}
        extension: str = type_file_dict[self.view.cbxFileType.currentText()]

        file_path, _ = QFileDialog.getOpenFileName(self.view, 
                                                   f"Открыть {self.view.cbxFileType.currentText()}", 
                                                   "", extension)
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
                    # Настраиваем автоудаление диалога
                    dialog_choice_sheets.finished.connect(dialog_choice_sheets.deleteLater)
                    
                    # Берем результат работы диалога
                    result_dialog = dialog_choice_sheets.exec()
                    if result_dialog == QDialog.DialogCode.Accepted:
                        sheets = dialog_choice_sheets_contr.get_selected_sheets()
                    else:
                        return
                
                # Создаем окно просмотра первых 30 строк каждой страницы Excel
                # (чтобы пользователь мог указать заголовки для листов)
                dialog_loader_excel_veiw = DialogLoaderExcelView(parent=self.view)
                dialog_loader_excel_contr = DialogLoaderExcelController(file_path, dialog_loader_excel_veiw,
                                                            parent_width=self.view.width(), sheets_list = sheets)
                
                dialog_loader_excel_contr.load_excel()

                # Подгонка ширины диалогового окна предпросмотра
                # по ширине главного окна
                customize_window_size(dialog_loader_excel_veiw)

                # Настраиваем автоудаление диалога предпросмотра Excel
                dialog_loader_excel_veiw.finished.connect(dialog_loader_excel_veiw.deleteLater)
                
                # Берем результат работы диалога предпросмотра Excel
                result_dialog = dialog_loader_excel_veiw.exec()
                if result_dialog == QDialog.DialogCode.Accepted:
                    new_headers = dialog_loader_excel_contr.get_new_headers_dict()
                    selected_rows = dialog_loader_excel_contr.get_selected_rows_dict()
                    excel_sheets = get_excel_data(file_path, new_headers, selected_rows)
                    self.view.tabData.clear() 
                    # Выводим данные на закладки
                    for sheet_name, df in excel_sheets.items():
                        cur_model = DataToPandas(df)
                        cur_table = QTableView()
                        cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
                        cur_table.setModel(cur_model)
                        cur_model.update_data(df)
                        # Настройка отображения таблицы
                        w = self.view.width() - self.view.frRight.width() - 20
                        set_equal_interactive_columns(cur_table, df.shape[1], w)
                        # На всякий случай гарантируем жирность через CSS (если стили ОС попытаются его перекрыть)
                        cur_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")
                        self.view.tabData.addTab(cur_table, str(sheet_name))
                    # После загрузки данных устанавливаем
                    # первую вкладку
                    self.view.tabData.setCurrentIndex(0) 
                    # Обновляем информацию о пути к файлу
                    self.view.leChoiceFile.setText(file_path)   
                else:
                    return
            # Если расширение файла - это CSV
            elif file_ext == '.csv':
                # Выполняем обзор файла CSV
                csv_info = get_csv_info(file_path)
                # Если файл пустой или не найден
                if csv_info["status"] == "failure":
                    QMessageBox.critical(self.view, 'Ошибка', csv_info["message"])
                    return
                
                dialog_loader_csv_view = DialogLoaderCsvView(self.view)
                dialog_loader_csv_contr = DialogLoaderCsvController(file_path, dialog_loader_csv_view, 
                                                                    parent_width=self.view.width())
                dialog_loader_csv_contr.load_csv(file_path)

                # Подгонка ширины диалогового окна предпросмотра
                # по ширине главного окна
                customize_window_size(dialog_loader_csv_view)

                # Настраиваем автоудаление диалога предпросмотра Excel
                dialog_loader_csv_view.finished.connect(dialog_loader_csv_view.deleteLater)
                result_dialog = dialog_loader_csv_view.exec()
                if result_dialog == QDialog.DialogCode.Accepted:
                    self.view.tabData.clear()
                else:
                    return
                
            else:
                QMessageBox.warning(self.view, 'Предупреждение', 'Файл не соответствует разрешенным типам данных.')
        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка", f"При загрузке файла произошла ошибка:\n {e}")

