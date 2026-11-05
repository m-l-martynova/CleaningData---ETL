from typing import cast, Iterator, TypedDict, Optional
from views import MainView, DialogLoaderExcelView, DialogLoaderCsvView, DialogChoiceSheets
from loader_excel_contr import DialogLoaderExcelController
from loader_csv_contr import DialogLoaderCsvController
from choice_sheets_contr import DialogChoiceSheetsController
from cleaning_data import DataToPandas
import pandas as pd
from PySide6.QtWidgets import (QApplication, QMainWindow, QTableView, QCheckBox, QDialog,
                             QPushButton, QWidget, QFileDialog, QMessageBox, QLabel, QHeaderView)
from PySide6.QtCore import Qt, QThread, Signal, Slot
from util_files import get_extension, get_excel_data, get_excel_info, get_csv_info, clear_df, load_csv_file, CsvConfig
from util_qt import set_equal_interactive_columns

###################################
# Класс потока загрузки CSV файла #
###################################
class CsvLoaderThread(QThread):
    # Сигналы для связи с главным окном
    progress_changed = Signal(int)       # Передает процент выполнения (0-100)
    loading_finished = Signal(dict)      # Передает итоговый словарь с DataFrame и битыми строками

    def __init__(self, file_path: str, csv_config: CsvConfig):
        super().__init__()
        self.file_path = file_path
        self.csv_config = csv_config

    def run(self):
        bad_lines_list: list[list[str]] = []
        
        def handle_bad_lines(bad_line: list[str]) -> None:
            bad_lines_list.append(bad_line)
            return None
        #quoting_mode = self.info_dict.get("quoting", csv.QUOTE_MINIMAL)
        
        # Читаем порциями, например, по 5000 строк, чтобы интерфейс часто обновлялся
        chunk_size = 5000 
        chunks = []
        rows_read = 0
        # Получаем итератор pandas
        try:
            reader: Iterator[pd.DataFrame] = pd.read_csv(
                self.file_path, 
                sep=self.csv_config.separator, 
                encoding=self.csv_config.encoding, 
                header=None, 
                on_bad_lines=handle_bad_lines, 
                engine='python',
                chunksize=chunk_size
            )
            total_rows = self.csv_config.rows
            for chunk in reader:
                 # chunk — это DataFrame на 5000 строк (или меньше в конце файла)
                chunks.append(chunk)
                rows_read += len(chunk)
                # Считаем процент (ограничиваем 95%, чтобы 100% было только при полном завершении)
                if total_rows > 0:
                    percent = min(int((rows_read / total_rows) * 100), 95)
                    self.progress_changed.emit(percent)  # Отправляем процент в главное окно

            # Объединяем все чанки в один DataFrame
            df = pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()
        except Exception as e:
            # На случай критической ошибки
            df = pd.DataFrame()
            return
        
        # 100% и отправка результата
        self.progress_changed.emit(100)
        self.loading_finished.emit({'bad_lines_list': bad_lines_list, 'df': df})
        return


##############################
##############################
## Контроллер главного окна ##
##############################
##############################
class MainController:
    def __init__(self, model: DataToPandas):
        self.model = model
        self.view = MainView()
        self.loader_thread: Optional[CsvLoaderThread] = None
        self.file_path:str = '' 
        # Ширина для настройки отображения таблиц с данными
        self.width_table = 0


        # Обработчик кнопки Выберите файл
        self.view.btnChoiceFile.clicked.connect(self.load_data)
        
        # Обработчик выбора космобокса Типа файла
        self.view.cbxFileType.currentTextChanged.connect(self.on_chb_file_type_changed)

    ##########################################
    # Обработка чекбокса Загружать все листы #
    ##########################################
    def on_chb_file_type_changed(self, text: str):
        if text == 'Excel':
            self.view.chbLoadAllSheets.setEnabled(True)
        else:
            self.view.chbLoadAllSheets.setEnabled(False)

    ##############################################
    # Загрузка большого CSV файл с прогрессбаром #
    ##############################################
    def load_big_csv(self, csv_config: CsvConfig):
        self.view.btnChoiceFile.setEnabled(False)
        self.view.progressBar.setVisible(True)
        self.view.progressBar.setValue(0)

        # Создаем поток загрузки CSV файла
        self.loader_thread = CsvLoaderThread(self.file_path, csv_config)
        # Подключаем сигналы из потока к методам главного окна (слотам)
        self.loader_thread.progress_changed.connect(self.update_progress)
        self.loader_thread.loading_finished.connect(self.on_loading_complete)

        # Запускаем поток (вызовет метод run() внутри CSVLoaderThread)
        self.loader_thread.start()


    @Slot(int)
    def update_progress(self, value: int):
        # Этот метод вызывается каждый раз, когда поток считает кусок данных
        self.view.progressBar.setValue(value)

    @Slot(dict)
    def on_loading_complete(self, result: dict):
        # Этот метод выполнится, когда файл полностью прочитается
        df = result['df']
        bad_lines_list = result['bad_lines_list']
        
        print(f"Загрузка завершена! Успешно прочитано строк: {len(df)}")
        print(f"Найдено битых строк: {len(bad_lines_list)}")

        # Разблокируем кнопку назад
        self.view.btnChoiceFile.setEnabled(True)
        
        df = clear_df(df)
        model = DataToPandas(df)
        table = QTableView()
        table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        table.setModel(model)
        model.update_data(df)
        
        # Настройка отображения колонок (равные столбцы)
        set_equal_interactive_columns(table, df.shape[1], self.width_table)
        
        self.view.tabData.addTab(table, 'Данные')
        self.view.leChoiceFile.setText(self.file_path)
        self.view.progressBar.setVisible(False)

        if len(bad_lines_list) > 0:
            QMessageBox.warning(self.view, 'Предупреждение', 
                                f'При загрузке файла\n{self.file_path}\n'         
                                f'обнаружены строки, не соответствующие общему формату.')
            print(bad_lines_list)

    #########################################
    # Подгонка ширины диалогового окна      #
    # предпросмотра по ширине главного окна #
    #########################################
    def customize_window_size(self, dialog_view: QDialog):
        main_size = self.view.geometry()
        dialog_loader_size = dialog_view.geometry()
        dialog_view.setGeometry(
            main_size.x(),          
            main_size.y(),        
            main_size.width()-20,      
            main_size.height()-20 
        )

    ################################################
    # Загрузка файла данных (.xlsx, .xls или .csv) #
    ################################################
    def load_data(self):
        # Определяем ширину для таблиц
        self.width_table = self.view.width() - self.view.frRight.width() - 20

        # Определяем тип файла
        type_file_dict = {'Excel': '(*.xlsx *.xls)', 'CSV': '(*.csv)'}
        extension: str = type_file_dict[self.view.cbxFileType.currentText()]

        self.file_path, _ = QFileDialog.getOpenFileName(self.view, 
                                                   f"Открыть {self.view.cbxFileType.currentText()}", 
                                                   "", extension)
        if not self.file_path:
            return
        
        file_ext = get_extension(self.file_path)
        try:
            # Если расширение файла - это Excel
            if file_ext in (".xlsx", ".xls"):
                # Получаем информацию о файле
                excel_info = get_excel_info(self.file_path)
                # Если файл пустой или не найден
                if excel_info["status"] == "failure":
                    QMessageBox.critical(self.view, 'Ошибка', excel_info["message"])
                    return
                sheets_info: dict = excel_info['sheets']

                # Если снята галочка Загружать все листы,
                # то показываем диалог с выбором листов
                if not self.view.chbLoadAllSheets.isChecked():
                    dialog_choice_sheets = DialogChoiceSheets(parent=self.view)
                    dialog_choice_sheets_contr = DialogChoiceSheetsController(self.file_path, dialog_choice_sheets, sheets_info)
                    # Настраиваем автоудаление диалога
                    dialog_choice_sheets.finished.connect(dialog_choice_sheets.deleteLater)
                    
                    # Берем результат работы диалога
                    result_dialog = dialog_choice_sheets.exec()
                    if result_dialog == QDialog.DialogCode.Accepted:
                        sheets_info = dialog_choice_sheets_contr.get_selected_sheets()
                    else:
                        return
                
                # Создаем окно просмотра первых 30 строк каждой страницы Excel
                # (чтобы пользователь мог указать заголовки для листов)
                dialog_loader_excel_veiw = DialogLoaderExcelView(parent=self.view)
                dialog_loader_excel_contr = DialogLoaderExcelController(self.file_path, dialog_loader_excel_veiw,
                                                            parent_width=self.view.width(), sheets_dict=sheets_info)
                
                dialog_loader_excel_contr.load_excel()

                # Подгонка ширины диалогового окна предпросмотра
                # по ширине главного окна
                self.customize_window_size(dialog_loader_excel_veiw)

                # Настраиваем автоудаление диалога предпросмотра Excel
                dialog_loader_excel_veiw.finished.connect(dialog_loader_excel_veiw.deleteLater)
                
                # Берем результат работы диалога предпросмотра Excel
                result_dialog = dialog_loader_excel_veiw.exec()
                if result_dialog == QDialog.DialogCode.Accepted:
                    new_headers = dialog_loader_excel_contr.get_new_headers_dict()
                    selected_rows = dialog_loader_excel_contr.get_selected_rows_dict()
                    # Получаем полные данные из Excel с учетом новых заголовков
                    excel_sheets = get_excel_data(self.file_path, new_headers, selected_rows)
                    self.view.tabData.clear() 
                    # Выводим данные на закладки
                    for sheet_name, df in excel_sheets.items():
                        cur_model = DataToPandas(df)
                        cur_table = QTableView()
                        cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
                        cur_table.setModel(cur_model)
                        cur_model.update_data(df)
                        # Настройка отображения колонок (равные столбцы)
                        set_equal_interactive_columns(cur_table, df.shape[1], self.width_table)
                        # На всякий случай гарантируем жирность через CSS (если стили ОС попытаются его перекрыть)
                        cur_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")
                        self.view.tabData.addTab(cur_table, str(sheet_name))
                    # После загрузки данных устанавливаем
                    # первую вкладку
                    self.view.tabData.setCurrentIndex(0) 
                    # Обновляем информацию о пути к файлу
                    self.view.leChoiceFile.setText(self.file_path)   
                else:
                    return
            # Если расширение файла - это CSV
            elif file_ext == '.csv':
                # Выполняем обзор файла CSV
                csv_config: CsvConfig = get_csv_info(self.file_path)
                # Если файл пустой или не найден
                if csv_config.review_status == False:
                    QMessageBox.critical(self.view, 'Ошибка', csv_config.message)
                    return
                
                dialog_loader_csv_view = DialogLoaderCsvView(self.view)
                dialog_loader_csv_contr = DialogLoaderCsvController(self.file_path, dialog_loader_csv_view, 
                                                                    parent_width=self.view.width(), csv_config=csv_config)
                dialog_loader_csv_contr.load_csv(self.file_path)

                # Подгонка ширины диалогового окна предпросмотра
                # по ширине главного окна
                self.customize_window_size(dialog_loader_csv_view)

                # Настраиваем автоудаление диалога предпросмотра CSV
                dialog_loader_csv_view.finished.connect(dialog_loader_csv_view.deleteLater)
                result_dialog = dialog_loader_csv_view.exec()
                if result_dialog == QDialog.DialogCode.Accepted:
                    self.view.tabData.clear()
                    # Загрузка данных CSV
                    if csv_config.rows < 20000:
                        # Загрузка маленького файла
                        result_load = load_csv_file(self.file_path, count_rows=None, csv_config=csv_config)
                        if result_load is None or result_load['df'] is None:
                            return QMessageBox.critical(self.view, 'Ошибка', f'Не удалось загрузить файл:\n{self.file_path}')
                        df = result_load['df']
                        df = clear_df(df)
                        model = DataToPandas(df)
                        table = QTableView()
                        table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
                        table.setModel(model)
                        model.update_data(df)
                        # Настройка отображения колонок (равные столбцы)
                        set_equal_interactive_columns(table, df.shape[1], self.width_table)
                        self.view.tabData.addTab(table, 'Данные')
                        if result_load['bad_lines_list'] is not None:
                            QMessageBox.warning(self.view, 'Предупреждение', 
                                                f'При загрузке файла\n{self.file_path}\n'         
                                                f'обнаружены строки, не соответствующие общему формату.')
                            print(list(result_load['bad_lines_list']))
                    else:
                        # Загрузка большого файла
                        self.load_big_csv(csv_config)

                    self.view.leChoiceFile.setText(self.file_path)
                else:
                    return
                
            else:
                QMessageBox.warning(self.view, 'Предупреждение', 'Файл не соответствует разрешенным типам данных.')
        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка", f"При загрузке файла произошла ошибка:\n {e}")

