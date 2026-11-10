from typing import cast, Iterator, Optional
from views import MainView, DialogLoaderView, DialogChoiceSheets
from loader_contr import DialogLoaderController
from choice_sheets_contr import DialogChoiceSheetsController
from data_to_pandas import DataToPandas
from PySide6.QtWidgets import (QApplication, QMainWindow, QTableView, QCheckBox, QDialog, QProgressDialog,
                             QPushButton, QWidget, QFileDialog, QMessageBox, QLabel, QHeaderView)
from PySide6.QtCore import Qt, QThread, Signal, Slot, QTimer
from util_files import (get_extension, get_excel_data, get_excel_info, get_csv_info, clear_df, 
                        get_csv_file, CsvConfig, ExcelConfig, ParserConfig)
from util_qt import set_equal_interactive_columns, customize_window_size, set_model_to_table, clear_tabwidget, set_enabled_controls
import pandas as pd
import os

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
        
        # 95% и отправка результата
        self.progress_changed.emit(95)
        self.loading_finished.emit({'bad_lines_list': bad_lines_list, 'df': df, 'csv_config': self.csv_config})
        return

###############################
# Класс потока загрузки Excel #
###############################
class ExcelLoaderThread(QThread):
    progress_changed = Signal(int)       # Передает процент выполнения (0-100)
    loading_finished = Signal(dict)      # Передает итоговый словарь с DataFrame и битыми строками
    status_changed = Signal(str)
    chunk_loaded = Signal(pd.DataFrame)

    def __init__(self, file_path: str, new_header: dict, rows_old_header: dict, chunk_size: int=25000):
        super().__init__()
        self.file_path = file_path
        self.new_header = new_header
        self.rows_old_header = rows_old_header
        self.chunk_size = chunk_size
        self.sheets_list = new_header.keys()

    def run(self):
        pass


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
        self.big_size: bool = False
        # Ширина для настройки отображения таблиц с данными
        self.width_table: int = 0
        self.excel_config: ExcelConfig | None = None
        self.csv_config: CsvConfig | None = None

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


   #############################################################
   # Обработка сигнала от потока прогрессбара CsvLoaderThread  #
   # (вызывается каждый раз, когда поток считает кусок данных) #
   #############################################################
    @Slot(int)
    def update_progress(self, value: int):
        # Этот метод вызывается каждый раз, когда поток считает кусок данных
        self.view.progressBar.setValue(value)

   
   ##########################################################################
   # Обработка сигнала от потока прогрессбара CsvLoaderThread               #
   # (выполнится, когда файл полностью прочитается (прогресс бар будет 95%) #
   ##########################################################################
    @Slot(dict)
    def on_loading_complete(self, result: dict):
        # Блокируем элементы управления
        set_enabled_controls(self.view, False)
        # Запускаем стандартное окно ожидания
        progress = QProgressDialog("Вывод данных в таблицу...", "", 0, 0, self.view)
        progress.setWindowTitle("Ожидайте...")
        progress.setWindowModality(Qt.WindowModality.WindowModal)  
        progress.setCancelButton(None)               # Убираем кнопку отмены
        progress.setMinimumDuration(0)               # Показывать окно мгновенно, без задержки
        progress.show()
        # Просим Qt перерисовать экран и отобразить окно незамедлительно,
        QApplication.processEvents() 

        
        df = result['df']
        bad_lines_list = result['bad_lines_list']
        csv_config = result['csv_config']
        
        print(f"Загрузка завершена! Успешно прочитано строк: {len(df)}")
        print(f"Найдено битых строк: {len(bad_lines_list)}")

        QTimer.singleShot(200, lambda: self.table_render(df, bad_lines_list, csv_config, progress))

    ##############################################
    # Отрисовка таблицы с большим объемом данных #
    ##############################################
    def table_render(self, df, bad_lines_list, csv_config, progress):
        if csv_config is not None and csv_config.new_header is not None and len(csv_config.new_header)>0:
            # Устанавиливаем заголовок, если он есть
            row_skip = csv_config.rows_old_header['csv'][-1] + 1
            df = clear_df(df, row_skip)
            # Получаем список с заголовком
            new_header_list = csv_config.new_header.get('csv')
            if new_header_list is not None and len(new_header_list) == len(df.columns):
                df.columns = new_header_list
        else:
            df = clear_df(df)

        # Очищаем закладки tabData
        clear_tabwidget(self.view.tabData)
        # Выводим информацию на закладки
        table = set_model_to_table(df, self.width_table)
        if table is not None:
            self.view.tabData.addTab(table, 'csv')
            self.view.leChoiceFile.setText(self.file_path)
            self.view.progressBar.setVisible(False)
        # Закрываем окно ожидания
        progress.close()
        # Разблокируем элементы управления
        set_enabled_controls(self.view, True)
        # Возвращаем правильное состояние чекбокса Загружать все листы
        current_file_type = self.view.cbxFileType.currentText()
        self.on_chb_file_type_changed(current_file_type)

        # Если есть битые строки
        if len(bad_lines_list) > 0:
            QMessageBox.warning(self.view, 'Предупреждение', 
                                f'При загрузке файла\n{self.file_path}\n'         
                                f'обнаружены строки, не соответствующие общему формату.')
            print(bad_lines_list)


    ################################################
    # Загрузка файла данных (.xlsx, .xls или .csv) #
    ################################################
    def load_data(self):
        # Определяем ширину для таблиц
        self.width_table = self.view.width() - self.view.frRight.width() - 20

        # Определяем тип файла
        type_file_dict = {'Excel': '(*.xlsx *.xls *.xlsb)', 'CSV': '(*.csv)'}
        extension: str = type_file_dict[self.view.cbxFileType.currentText()]

        self.file_path, _ = QFileDialog.getOpenFileName(self.view, 
                                                   f"Открыть {self.view.cbxFileType.currentText()}", 
                                                   "", extension)
        if not self.file_path:
            return
        # Определяем размер файла в мегабайтах
        file_size_mb = os.path.getsize(self.file_path) / (1024 * 1024)
        if file_size_mb > 15:
            self.big_size = True
        # Создаем (а в дальнейшем считываем конфигурацию Excel парсера)
        parser_config = ParserConfig()
        # Определяем расширение файла
        file_ext = get_extension(self.file_path)
        try:
            # Если расширение файла - это Excel (".xlsx", ".xls", ".xlsb")
            if file_ext in (".xlsx", ".xls", ".xlsb"):
                # Пока задаем конфигурацию парсера 
                # (в дальнейшем читаем из настроек и проверяем на совместимость с расширением файла)
                if file_ext == ".xls":
                    parser_config.engine = "xlrd"
                if file_ext == ".xlsb":
                    parser_config.engine = "calamine"
                if file_ext == ".xlsx" and self.big_size:
                    parser_config.engine = "calamine"
                    parser_config.search_dimension = False

                self.csv_config = None
                # Получаем информацию о файле Excel
                self.excel_config = get_excel_info(self.file_path, parser_config=parser_config)
                # Если файл пустой или не найден
                if self.excel_config.review_status == False:
                    QMessageBox.critical(self.view, 'Ошибка', self.excel_config.message)
                    return

                # Копируем листы Excel файла в self.excel_config.all_sheets_dict
                self.excel_config.all_sheets_dict = self.excel_config.copy_sheets_list()

                # Если снята галочка Загружать все листы,
                # то показываем диалог с выбором листов
                if not self.view.chbLoadAllSheets.isChecked():
                    dialog_choice_sheets = DialogChoiceSheets(parent=self.view)
                    dialog_choice_sheets_contr = DialogChoiceSheetsController(self.file_path, dialog_choice_sheets, self.excel_config.sheets_dict)
                    # Настраиваем автоудаление диалога
                    dialog_choice_sheets.finished.connect(dialog_choice_sheets.deleteLater)
                    
                    # Берем результат работы диалога
                    result_dialog = dialog_choice_sheets.exec()
                    if result_dialog == QDialog.DialogCode.Accepted:
                        # Обновляем список листов в self.excel_config.sheets_dict 
                        # (теперь в нем только выбранные листы, все листы в self.excel_config.all_sheets_dict)
                        self.excel_config.sheets_dict = dialog_choice_sheets_contr.get_selected_sheets()
                    else:
                        return
                
                # Создаем окно просмотра первых строк каждой страницы Excel
                # (чтобы пользователь мог указать заголовки для листов)
                dialog_loader_excel_veiw = DialogLoaderView('excel', parent=self.view)
                dialog_loader_excel_contr = DialogLoaderController(self.file_path, dialog_loader_excel_veiw,
                                                                    parent_width=self.view.width(), 
                                                                    mode='excel', excel_config = self.excel_config)
                
                dialog_loader_excel_contr.load_excel()

                # Подгонка ширины диалогового окна предпросмотра
                # по ширине главного окна
                customize_window_size(self.view, dialog_loader_excel_veiw)

                # Настраиваем автоудаление диалога предпросмотра Excel
                dialog_loader_excel_veiw.finished.connect(dialog_loader_excel_veiw.deleteLater)
                
                # Берем результат работы диалога предпросмотра Excel
                result_dialog = dialog_loader_excel_veiw.exec()
                if result_dialog == QDialog.DialogCode.Accepted:
                    # Получаем полные данные из Excel с учетом новых заголовков
                    excel_sheets = get_excel_data(self.file_path, self.excel_config)
                    # Очищаем закладки tabData
                    clear_tabwidget(self.view.tabData)
                    # Выводим данные на закладки
                    for sheet_name, df in excel_sheets.items():
                        cur_table = set_model_to_table(df, self.width_table)
                        if cur_table is not None:
                            self.view.tabData.addTab(cur_table, str(sheet_name))
                    # После загрузки данных устанавливаем
                    # первую вкладку
                    if self.view.tabData.count() > 0: 
                        self.view.tabData.setCurrentIndex(0) 
                    # Обновляем информацию о пути к файлу
                    self.view.leChoiceFile.setText(self.file_path)   
                else:
                    return
            # Если расширение файла - это CSV
            elif file_ext == '.csv':
                # Выполняем обзор файла CSV
                self.excel_config = None
                csv_config: CsvConfig = get_csv_info(self.file_path)
                # Если файл пустой или не найден
                if csv_config.review_status == False:
                    QMessageBox.critical(self.view, 'Ошибка', csv_config.message)
                    return
                
                dialog_loader_csv_view = DialogLoaderView('csv', self.view)
                dialog_loader_csv_contr = DialogLoaderController(self.file_path, dialog_loader_csv_view,  parent_width=self.view.width(),
                                                                 mode='csv', excel_config=None, csv_config=csv_config)
                dialog_loader_csv_contr.load_csv(self.file_path)

                # Подгонка ширины диалогового окна предпросмотра
                # по ширине главного окна
                customize_window_size(self.view, dialog_loader_csv_view)

                # Настраиваем автоудаление диалога предпросмотра CSV
                dialog_loader_csv_view.finished.connect(dialog_loader_csv_view.deleteLater)
                result_dialog = dialog_loader_csv_view.exec()
                if result_dialog == QDialog.DialogCode.Accepted:
                    self.view.tabData.clear()
                    # Загрузка данных CSV
                    if csv_config.rows < 20000 and csv_config.cols < 50:
                        # Загрузка маленького файла
                        result_load = get_csv_file(self.file_path,csv_config=csv_config)
                        if result_load is None or result_load['df'] is None:
                            return QMessageBox.critical(self.view, 'Ошибка', f'Не удалось загрузить файл:\n{self.file_path}')
                        df = result_load['df']
                        table = set_model_to_table(df, self.width_table)
                        clear_tabwidget(self.view.tabData)
                        if table is not None:
                            self.view.tabData.addTab(table, 'csv')
                        # Если есть битые строки    
                        if result_load['bad_lines_list'] is not None:
                            QMessageBox.warning(self.view, 'Предупреждение', 
                                                f'При загрузке файла\n{self.file_path}\n'         
                                                f'обнаружены строки, не соответствующие общему формату.')
                            print(list(result_load['bad_lines_list']))
                    else:
                        # Загрузка большого файла
                        self.load_big_csv(csv_config)
                    # Обновляем информацию о пути к файлу
                    self.view.leChoiceFile.setText(self.file_path)
                else:
                    return
                
            else:
                QMessageBox.warning(self.view, 'Предупреждение', 'Файл не соответствует разрешенным типам данных.')
        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка", f"При загрузке файла произошла ошибка:\n {e}")