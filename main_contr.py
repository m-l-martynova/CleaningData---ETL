import pandas as pd
import os, math
import threading, time
from typing import Iterator, Optional
from PySide6.QtWidgets import (QApplication, QDialog, QProgressDialog,
                             QFileDialog, QMessageBox, QPlainTextEdit)
from PySide6.QtCore import Qt, QObject, QThread, Signal, Slot, QTimer
from views import MainView, DialogLoaderView, DialogChoiceSheets
from loader_contr import DialogLoaderController
from choice_sheets_contr import DialogChoiceSheetsController
from data_to_pandas import DataToPandas
from util_data import (get_extension, get_excel_info, get_csv_info, get_data, set_new_header,
                        DataConfig, ParserConfig, get_info_sheet_text, get_info_data_config)
from util_qt import (customize_window_size, set_model_to_table, clear_tabwidget, set_enabled_controls)


##################################################
# Класс потока загрузки данных из больших файлов #
##################################################
class DataLoaderThread(QThread):
    # Сигналы для связи с главным окном
    progress_changed = Signal(int)       # Передает процент выполнения (0-100)
    loading_finished = Signal(dict)      # Передает итоговый словарь с DataFrame и битыми строками
    loading_failed = Signal(str)

    # Словарь для вычисления обновления прогрессбара
    ENGINE_SPEED_MB_PER_SEC = {
        'csv_pyarrow': 180.0,   # пока нет
        'csv_c': 60.0,          # пока нет
        'python': 20.0,         # CSV с обработкой плохих строк
        'calamine': 20.0,       # Универсальный быстрый движок для Excel (Rust)
        'pyxlsb': 30.0,         # Бинарный Excel (.xlsb)
        'xlrd': 25.0,           # Старый Excel (.xls)
        'openpyxl': 3.5,        # Стандартный движок для .xlsx (Python)
    }

    def __init__(self, data_config: DataConfig, count_rows: int | None =None, set_header: bool = True):
        super().__init__()
        self.data_config = data_config
        self.count_rows = count_rows
        self.set_header = set_header
        self._is_loading = False

    
    def stop_gracefully(self):
        # Останавливаем цикл в _simulate_progress
        self._is_loading = False
        # Блокируем отправку сигналов в уже закрывающееся окно
        self.blockSignals(True)
    
    #####################################
    # Примерное обновление прогрессбара #
    #####################################
    def _simulate_progress(self):
        # Получаем размер файла в мегабайтах
        try:
            file_size_mb = os.path.getsize(self.data_config.file_path) / (1024 * 1024)
        except OSError:
            file_size_mb = 10.0
        # Определяем скорость под выбранный движок
        engine = getattr(self.data_config, 'engine', None) or 'calamine'
        speed_mb_s = self.ENGINE_SPEED_MB_PER_SEC.get(engine, 20.0)
        # Определяем примерное время
        estimated_seconds = max(0.4, file_size_mb / speed_mb_s)
        start_time = time.time()

        while self._is_loading:
            elapsed = time.time() - start_time
            # Плавная кривая от 0.0 до 1.0
            progress_ratio = 1.0 - math.exp(-1.6 * (elapsed / estimated_seconds))
            # Масштабируем от 0% до 95%
            current_percent = int(progress_ratio * 95)
            self.progress_changed.emit(min(current_percent, 95))
            
            time.sleep(0.1)    
    
    
    ################
    # Старт потока #
    ################
    def run(self):
        try:
            self._is_loading = True
            # Запускаем фоновый поток-таймер, который плавно двигает прогресс, пока Rust читает файл
            timer_thread = threading.Thread(
                target=self._simulate_progress, 
                #args=(self.total_rows,), 
                daemon=True
            )
            timer_thread.start()
            # Получаем данные
            data = get_data(self.data_config, self.count_rows, self.set_header)
            self._is_loading = False
            timer_thread.join(timeout=0.5)

            self.progress_changed.emit(95)
            self.loading_finished.emit({'data': data, 'data_config': self.data_config})
        except Exception as e:
            self._is_loading = False
            error_text = f'При загрузке файла {self.data_config.file_path}\nПроизошла ошибка:\n{e}'
            self.loading_failed.emit(error_text)
            return



##############################
##############################
## Контроллер главного окна ##
##############################
##############################
class MainController(QObject):
    def __init__(self, model: DataToPandas):
        self.model = model
        self.view = MainView()
        self.data_loader_thread: Optional[DataLoaderThread] = None
        self.file_path:str = ''
        self.big_size: bool = False
        self.data_config: DataConfig | None = None
        # Ширина для настройки отображения таблиц с данными
        self.width_table: int = 0
        # Текущий индекс вкладок с данными и информацией
        self._current_idx_tabs = 0

        # Связываем сигналы от вкладок
        self.view.tabData.currentChanged.connect(self._sync_tab_info)
        self.view.tabInfo.currentChanged.connect(self._sync_tab_data)

        # Обработчик кнопки Выберите файл
        self.view.btnChoiceFile.clicked.connect(self.load_data)
        
        # Обработчик выбора космобокса Типа файла
        self.view.cbxFileType.currentTextChanged.connect(self.on_chb_file_type_changed)

        # Подключаем сигнал окна к методу контроллера
        self.view.window_closing.connect(self.on_app_closing)


    #######################
    # Имя текущей вкладки #
    #######################
    @property
    def _current_sheet_name(self) -> str:
        # Если вкладки еще не созданы, возвращаем пустую строку во избежание ошибок
        if self.view.tabData.count() == 0:
            return ""
        return self.view.tabData.tabText(self._current_idx_tabs)


    ##########################
    # Закрываем главное окно #
    ##########################
    def on_app_closing(self):
        # Проверяем, работает ли поток прямо сейчас
        if self.data_loader_thread is not None and self.data_loader_thread.isRunning():
            # Глушим сигналы и останавливаем таймер прогресса
            self.data_loader_thread.stop_gracefully()
            # Меняем курсор на "песочные часы", пока файл дочитывается
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            # Ждем завершения потока (максимум 3 секунды, чтобы не зависнуть навечно)
            self.data_loader_thread.wait(3000)
            QApplication.restoreOverrideCursor()

    
    #########################
    # Синхронизация вкладок #
    #########################
    def _sync_tab_info(self, index: int):
        self._current_idx_tabs = index
        # Блокируем сигналы второго таба, чтобы он не вызывал обратное переключение
        self.view.tabInfo.blockSignals(True)
        self.view.tabInfo.setCurrentIndex(index)
        self.view.tabInfo.blockSignals(False)
    def _sync_tab_data(self, index: int):
        self._current_idx_tabs = index
        # Блокируем сигналы первого таба, чтобы избежать рекурсии
        self.view.tabData.blockSignals(True)
        self.view.tabData.setCurrentIndex(index)
        self.view.tabData.blockSignals(False)


    ##########################################
    # Обработка чекбокса Загружать все листы #
    ##########################################
    def on_chb_file_type_changed(self, text: str):
        if text == 'Excel':
            self.view.chbLoadAllSheets.setEnabled(True)
        else:
            self.view.chbLoadAllSheets.setEnabled(False)

    ###########################
    # Разблокировка контролов #
    ###########################
    def unblock_controls(self):
        # Разблокируем элементы управления
        set_enabled_controls(self.view, True)
        # Возвращаем правильное состояние чекбокса Загружать все листы
        current_file_type = self.view.cbxFileType.currentText()
        self.on_chb_file_type_changed(current_file_type)


   ###############################################################
   # Обработка сигнала от потока прогрессбара CsvLoaderThread    #
   # (вызывается каждый раз, когда поток прочитает кусок данных) #
   ###############################################################
    @Slot(int)
    def update_progress(self, value: int):
        # Этот метод вызывается каждый раз, когда поток считает кусок данных
        self.view.progressBar.setValue(value)

   
   ##########################################################################
   # Обработка сигнала от потока прогрессбара DataLoaderThread              #
   # (выполнится, когда файл полностью прочитается (прогресс бар будет 95%) #
   ##########################################################################
    @Slot(dict)
    def on_loading_complete(self, result: dict):
        # Распаковываем результаты работы потока
        data = result['data']
        data_config = result['data_config']
        # Отправляем данные в функцию вывода на закладки QTabWidget
        QTimer.singleShot(50, lambda: self.output_data_tab_widget(data, data_config))


    ######################################
    # Обработка сигнала об ошибке потока #
    ######################################
    @Slot(str)
    def on_loading_error(self, error_msg: str):
        QMessageBox.critical(self.view, 'Ошибка', error_msg)
    

    ############################
    # Вывод данных на закладки #
    ############################
    def output_data_tab_widget(self, data: dict, data_config: DataConfig):
        try:
            # Переприсваиваем data_config на случай, 
            # если при получении данных через поток поменялся словарь sheets_dict
            self.data_config = data_config

            if data is None or len(data['data']) == 0:
                QMessageBox.critical(self.view, 'Ошибка', f'Не удалось загрузить данные из файла:\n{self.file_path}')
                return
            if self.data_config.file_type == 'CSV':
                bad_lines_list = data['bad_lines_list']
            # Получаем ОСНОВНЫЕ ДАННЫЕ ИЗ ФАЙЛА 
            # (в виде словаря) имя листа: df
            data = data['data']

            # Очищаем закладки tabData
            clear_tabwidget(self.view.tabData)
            self.view.tabInfo.clear()
            # ВЫВОДИМ ДАННЫЕ НА ЗАКЛАДКИ tabData и tabInfo
            for sheet_name, df in data.items():
                if df.empty:
                    continue
                cur_table = set_model_to_table(df, self.width_table)
                if cur_table is not None:
                    self.view.tabData.addTab(cur_table, str(sheet_name))
                    # Создание закладок для информации 
                    cur_ptxt_info = QPlainTextEdit()
                    cur_ptxt_info.setReadOnly(True)
                    cur_ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                    cur_ptxt_info.setPlainText(str(get_info_sheet_text(self.data_config, sheet_name)))
                    self.view.tabInfo.addTab(cur_ptxt_info, str(sheet_name))
            # Выводим общую информацию о файле
            self.view.lbFileInfo.setText(get_info_data_config(self.data_config))
            # Устанавливаем закладки на нулевые позиции
            self._current_idx_tabs = 0
            if self.view.tabData.count() > 0: 
                self.view.tabData.setCurrentIndex(0)
            if self.view.tabInfo.count() > 0: 
                self.view.tabInfo.setCurrentIndex(0)

            # Делаем прогрессбар невидимым
            self.view.progressBar.setVisible(False)
            # Разблокируем элементы управления
            self.unblock_controls()
            # Обновляем информацию о пути к файлу
            self.view.leChoiceFile.setText(self.file_path)  

            # Если есть битые строки в файле CSV   
            if self.data_config.file_type == 'CSV' and bad_lines_list is not None and len(bad_lines_list) > 0:
                QMessageBox.warning(self.view, 'Предупреждение', 
                                    f'При загрузке файла\n{self.file_path}\n'         
                                    f'обнаружены строки, не соответствующие общему формату.')
                print(list(bad_lines_list))
        except:
            pass
    

    ##############################################
    # Отрисовка таблицы с большим объемом данных #
    ##############################################
    def table_render(self, df: pd.DataFrame, bad_lines_list: list, data_config: DataConfig, progress: QProgressDialog):
        # Устанавливаем заголовок, если он есть
        df = set_new_header(df, data_config, data_config.csv_name)
        # Очищаем закладки tabData
        clear_tabwidget(self.view.tabData)
        # Выводим информацию на закладки
        table = set_model_to_table(df, self.width_table)
        if table is not None:
            self.view.tabData.addTab(table, data_config.csv_name)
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
        type_file_dict = {'Excel': '(*.xlsx *.xls *.xlsb *.xlsm)', 'CSV': '(*.csv)'}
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
        # Создаем (а в дальнейшем считываем конфигурацию парсера файлов)
        parser_config = ParserConfig()
        # Определяем расширение файла
        file_ext = get_extension(self.file_path)
        # Проверяем, что расширение файла соответствует разрешенным
        if file_ext not in (".xlsx", ".xls", ".xlsb", ".xlsm", ".csv"):
            QMessageBox.warning(self.view, 'Предупреждение', 'Файл не соответствует разрешенным типам данных.')
            return
        try:
            # БЛОКИРУЕМ ЭЛЕМЕНТЫ УПРАВЛЕНИЯ
            set_enabled_controls(self.view, False)
            QApplication.processEvents()

            self.data_config = None
            # Если расширение файла - это Excel (".xlsx", ".xls", ".xlsb", ".xlsm")
            if file_ext in (".xlsx", ".xls", ".xlsb", ".xlsm"):
                # Пока задаем конфигурацию парсера (по умолчанию стоит openpyxl, что подойдет для .xlsx и .xlsm)
                # (в дальнейшем читаем из настроек и проверяем на совместимость с расширением файла)
                if file_ext == ".xls":
                    parser_config.excel_engine = "xlrd"
                if file_ext in (".xlsb", ".xlsm"):
                    parser_config.excel_engine = "calamine"
                if file_ext == ".xlsx" and self.big_size:
                    parser_config.excel_engine = "calamine"
                                
                # ПОЛУЧАЕМ self.DATA_CONFIG
                # из обзора файла Excel 
                self.data_config = get_excel_info(self.file_path, parser_config=parser_config)
            # Если расширение файла - это CSV (".csv")
            if file_ext == '.csv':
                # из обзора файла CSV
                self.data_config = get_csv_info(self.file_path)
            
            # Если файл пустой или не найден 
            # или self.data_config не инициализировался
            if self.data_config is not None:
                if self.data_config.review_status == False:
                    QMessageBox.critical(self.view, 'Ошибка', self.data_config.message)
                    return
            else:
                QMessageBox.critical(self.view, 'Ошибка', f'Не удалось получить обзорную информацию о файле:\n{self.file_path}')
                return
            
            if self.data_config.file_type == 'Excel':
                # Копируем листы Excel файла в self.excel_config.all_sheets_dict
                self.data_config.all_sheets_dict = self.data_config.copy_sheets_list()
                
                # Если снята галочка Загружать все листы,
                # то показываем ДИАЛОГ С ВЫБОРОМ ЛИСТОВ EXCEL
                if not self.view.chbLoadAllSheets.isChecked():
                    dialog_choice_sheets = DialogChoiceSheets(parent=self.view)
                    dialog_choice_sheets_contr = DialogChoiceSheetsController(self.file_path, dialog_choice_sheets, self.data_config.sheets_dict)
                    # Настраиваем автоудаление диалога
                    dialog_choice_sheets.finished.connect(dialog_choice_sheets.deleteLater)
                    # Берем результат работы диалога
                    result_dialog = dialog_choice_sheets.exec()
                    # Если РЕЗУЛЬТАТ РАБОТЫ ДИАЛОГА ВЫБОРА ЛИСТОВ = OK
                    if result_dialog == QDialog.DialogCode.Accepted:
                        # Обновляем список листов в self.excel_config.sheets_dict 
                        # (теперь в нем только выбранные листы, все листы в self.excel_config.all_sheets_dict)
                        self.data_config.sheets_dict = dialog_choice_sheets_contr.get_selected_sheets()
                    else:
                        # Если окно закрыто с cancel, 
                        # то разблокируем контролы
                        self.unblock_controls()
                        return
                
            # Создаем ДИАЛОГ ПРЕДПРОСМОТРА EXCEL
            # (чтобы пользователь мог указать заголовки для листов и т.д.)
            dialog_loader_veiw = DialogLoaderView(self.data_config.file_type, parent=self.view)
            dialog_loader_contr = DialogLoaderController(dialog_loader_veiw, parent_width=self.view.width(), 
                                                                data_config=self.data_config, count_rows=parser_config.count_rows_preview)
            
            dialog_loader_contr.load_data_preview()


            # Подгонка ширины диалогового окна предпросмотра
            # по ширине главного окна
            customize_window_size(self.view, dialog_loader_veiw)
            # Настраиваем автоудаление диалога предпросмотра
            dialog_loader_veiw.finished.connect(dialog_loader_veiw.deleteLater)
            result_dialog = dialog_loader_veiw.exec()
            # Если РЕЗУЛЬТАТ РАБОТЫ ДИАЛОГА ПРЕДПРОСМОТРА = OK
            if result_dialog == QDialog.DialogCode.Accepted:
                # ПОЛУЧАЕМ ДАННЫЕ ИЗ ФАЙЛА ДЛЯ ГЛАВНОГО ОКНА    
                if self.big_size == False:
                    # БЛОКИРУЕМ ЭЛЕМЕНТЫ УПРАВЛЕНИЯ (приходится делать повторно)
                    set_enabled_controls(self.view, False)
                    QApplication.processEvents()
                    # Если файл маленький    
                    data: dict = get_data(self.data_config, parser_config.count_rows, set_header=True)
                    self.output_data_tab_widget(data, self.data_config)
                else:
                    # Если файл большой 
                    # ПОКАЗЫВАЕМ ПРОГРЕССБАР И ЗАПУСКАЕМ ПОТОК
                    self.view.progressBar.setVisible(True)
                    self.view.progressBar.setValue(0)
                    # БЛОКИРУЕМ ЭЛЕМЕНТЫ УПРАВЛЕНИЯ (приходится делать повторно)
                    set_enabled_controls(self.view, False)
                    QApplication.processEvents()
                    # Создаем поток
                    self.data_loader_thread = DataLoaderThread(self.data_config,
                                                               count_rows=parser_config.count_rows, set_header=True)
                    # Подключаем сигналы из потока к методам главного окна (слотам)
                    self.data_loader_thread.progress_changed.connect(self.update_progress)
                    self.data_loader_thread.loading_finished.connect(self.on_loading_complete)

                    # Запускаем поток (вызовет метод run() внутри DataLoaderThread)
                    self.data_loader_thread.start()
            else:
                # Если окно закрыто с cancel, 
                # то разблокируем контролы
                self.unblock_controls()
        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка", f"Произошла ошибка:\n {e}")
            self.unblock_controls()