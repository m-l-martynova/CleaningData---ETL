import pandas as pd
import math
import os
import threading
import time
from typing import cast
from PySide6.QtCore import QEventLoop, QObject, Qt, QThread, QTimer, Signal, Slot
from PySide6.QtWidgets import QApplication, QDialog, QFileDialog, QMessageBox, QPlainTextEdit, QProgressDialog, QTableView
from PySide6.QtGui import QUndoStack, QKeySequence, QUndoGroup
from choice_sheets_contr import DialogChoiceSheetsController
from data_to_pandas import DataToPandas
from preview_contr import DialogPreviewController
from setting_contr import DialogSettingsController
from edit_row_contr import DialogEditRowController
from views import DialogChoiceSheets, DialogPreviewView, MainView, DialogSettings, DialogEditRow
from util_data import (DataConfig, get_csv_info, get_data, get_excel_info, get_extension,
                       get_info_data_config, get_info_sheet_text)
from util_qt import (clear_tabwidget, clear_table, customize_window_size, set_enabled_controls, set_model_to_table,
                     create_dialog_question)
from util_common import AppConfig, get_str_nested_list, format_read_error


##################################################
# Класс потока загрузки данных из больших файлов #
##################################################
class DataLoaderThread(QThread):
    # Сигналы для связи с главным окном
    progress_changed = Signal(int)  # Передает процент выполнения (0-100)
    loading_finished = Signal(dict)  # Передает итоговый словарь с DataFrame и битыми строками
    loading_failed = Signal(str)

    # Словарь для вычисления обновления прогрессбара
    ENGINE_SPEED_MB_PER_SEC = {
        'pyarrow': 180.0,  # CSV
        'c': 60.0,  # CSV
        'python': 20.0,  # CSV с обработкой плохих строк
        'calamine': 20.0,  # Универсальный быстрый движок для Excel (Rust)
        'pyxlsb': 30.0,  # Бинарный Excel (.xlsb)
        'xlrd': 25.0,  # Старый Excel (.xls)
        'openpyxl': 3.5,  # Стандартный движок для .xlsx (Python)
    }

    def __init__(self, data_config: DataConfig, count_rows: int | None = None, set_header: bool = True):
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
        timer_thread = None
        try:
            self._is_loading = True
            # Запускаем фоновый поток-таймер, который плавно двигает прогресс, пока Rust читает файл
            timer_thread = threading.Thread(
                target=self._simulate_progress,
                # args=(self.total_rows,),
                daemon=True,
            )
            timer_thread.start()
            # Получаем данные
            all_data = get_data(self.data_config, self.count_rows, self.set_header)
            self._is_loading = False
            timer_thread.join(timeout=0.5)
            # Отправляем сигналы
            self.progress_changed.emit(95)
            self.loading_finished.emit({'all_data': all_data})
        except Exception as e:
            self._is_loading = False
            if timer_thread is not None and timer_thread.is_alive():
                timer_thread.join(timeout=0.5)
            error_text = format_read_error(e, self.data_config.file_path, self.data_config.engine)
            self.loading_failed.emit(error_text)
            return


##############################
##############################
## Контроллер главного окна ##
##############################
##############################
class MainController(QObject):
    # Глубина отмены.
    UNDO_LIMIT = 30
    TYPE_FILE_DICT = {'Excel': '(*.xlsx *.xls *.xlsb *.xlsm)', 'CSV': '(*.csv)', 'Ods': '(*.ods)'}
    SAVE_FILE_DICT = {"Excel": "(*.xlsx *.xlsm)", "CSV": "(*.csv)", "Ods": "(*.ods)",}

    def __init__(self, model: DataToPandas):
        self.model = model
        self.view = MainView()
        self.data_loader_thread: DataLoaderThread | None = None
        self.file_path: str = ''
        self.big_size: bool = False
        self.data_config: DataConfig | None = None
        self.app_config: AppConfig = AppConfig.load()
        # Ширина для настройки отображения таблиц с данными
        self.width_table: int = 0
        # Текущий индекс вкладок с данными и информацией
        self._current_idx_tabs = 0

        # Отмена действий
        # Создаём единую группу стеков отмены для главного окна
        self.undo_group = QUndoGroup(self.view)
        # Словарь стеков отмены: {имя листа: его личный QUndoStack}
        self.undo_stacks_dict: dict[str, QUndoStack] = {}

        # Привязываем actUndo и actRedo из Qt Designer к undo_group
        self.view.actUndo.triggered.connect(self.undo_group.undo)
        self.view.actUndo.setShortcut(QKeySequence.StandardKey.Undo)
        self.view.actRedo.triggered.connect(self.undo_group.redo)
        self.view.actRedo.setShortcuts(QKeySequence.StandardKey.Redo)
        # Устанавливаем доступность контролов Undo Redo
        self.view.actUndo.setEnabled(False)
        self.view.actRedo.setEnabled(False)
        self.undo_group.canUndoChanged.connect(self.view.actUndo.setEnabled)
        self.undo_group.canRedoChanged.connect(self.view.actRedo.setEnabled)
        # Автоматически обновляем текст ("Отменить Изменение ячейки (0, 1)")
        self.undo_group.undoTextChanged.connect(
            lambda text: self.view.actUndo.setText(f"Отменить {text}" if text else "Отменить")
        )
        self.undo_group.redoTextChanged.connect(
            lambda text: self.view.actRedo.setText(f"Повторить {text}" if text else "Повторить")
        )

        # Следим за переключением и закрытием вкладки tabData
        self.view.tabData.currentChanged.connect(self.on_tab_data_changed)
        self.view.tabData.tabCloseRequested.connect(self.close_tab)

        # Связываем сигналы от вкладок
        self.view.tabData.currentChanged.connect(self._sync_tab_info)
        self.view.tabInfo.currentChanged.connect(self._sync_tab_data)

        # Обработчик кнопки Выберите файл и пункта меню Импортировать файл
        self.view.actChoiceFile.triggered.connect(self.load_data)
        # Пункт меню Настройки
        self.view.actShowSettings.triggered.connect(self.show_setting)
        # Кнопка и пункт меню Редактировать строку
        self.view.actEditRow.triggered.connect(self.show_edit_row)
        # Кнопка и пункт меню Сохранить
        self.view.actSave.triggered.connect(self.save_to_file)

        # Обработчик выбора космобокса Тип файла
        self.view.cbFileType.currentTextChanged.connect(self.on_cb_file_type_changed)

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

    def get_current_undo_stack(self) -> QUndoStack | None:
        """Удобный метод, чтобы получить стек активной вкладки при открытии редактора строки."""
        return self.undo_group.activeStack()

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


    def on_tab_data_changed(self, index: int):
        sheet_name = self.view.tabData.tabText(index)
        # При смене вкладки переключаем активный стек в QUndoGroup
        stack = self.undo_stacks_dict.get(sheet_name)
        # Если вкладок нет (index == -1), передастся None, и кнопки Undo/Redo сами станут серыми
        if stack:
            self.undo_group.setActiveStack(stack)

    def close_tab(self, index: int):
        # Очистка памяти при закрытии вкладки.
        # Берём имя и таблицу именно той вкладки, на крестик которой нажали (index).
        sheet_name = self.view.tabData.tabText(index)
        cur_table = cast(QTableView, self.view.tabData.widget(index))
        # Удаляем стек из группы и словаря (он удалится сам вместе с cur_table, так как cur_table — его parent)
        if stack := self.undo_stacks_dict.pop(sheet_name, None):
            self.undo_group.removeStack(stack)
        clear_table(cur_table)
        self.view.tabData.removeTab(index)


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
    def on_cb_file_type_changed(self, text: str):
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
        current_file_type = self.view.cbFileType.currentText()
        self.on_cb_file_type_changed(current_file_type)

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
        all_data = result['all_data']
        # Отправляем данные в функцию вывода на закладки QTabWidget
        QTimer.singleShot(50, lambda: self.output_data_tab_widget(all_data))

    ######################################
    # Обработка сигнала об ошибке потока #
    ######################################
    @Slot(str)
    def on_loading_error(self, error_msg: str):
        QMessageBox.critical(self.view, 'Ошибка', error_msg)
        self.view.progressBar.setVisible(False)
        self.unblock_controls()

    ############################
    # Вывод данных на закладки #
    ############################
    def output_data_tab_widget(self, all_data: dict):
        try:
            if not all_data or not all_data.get('data') or not all_data.get('data_config'):
                QMessageBox.critical(self.view, 'Ошибка', f'Не удалось загрузить данные из файла:\n{self.file_path}')
                return
            bad_lines_list: list[list[str]] = []
            if all_data.get('bad_lines_list'):
                bad_lines_list = all_data['bad_lines_list']
            # Получаем ОСНОВНЫЕ ДАННЫЕ ИЗ ФАЙЛА
            # (в виде словаря) имя листа: df
            data: dict[str, pd.DataFrame] = all_data['data']
            new_data_config: DataConfig = all_data['data_config']
            # ОБНОВЛЯЕМ КОНФИГ
            self.data_config = new_data_config

            # Очищаем закладки
            self.view.tabData.blockSignals(True)
            self.view.tabInfo.blockSignals(True)
            clear_tabwidget(self.view.tabData)
            self.view.tabInfo.clear()
            # ВЫВОДИМ ДАННЫЕ НА ЗАКЛАДКИ tabData и tabInfo
            for sheet_name, df in data.items():
                if df.empty:
                    continue
                # Создаём личный стек отмены для этой вкладки
                stack = QUndoStack(self.undo_group)
                stack.setUndoLimit(self.UNDO_LIMIT)
                self.undo_stacks_dict[sheet_name] = stack
                cur_table = set_model_to_table(df, self.width_table, stack)
                if cur_table is not None:
                    self.view.tabData.addTab(cur_table, str(sheet_name))
                    # Создание закладок для информации
                    cur_ptxt_info = QPlainTextEdit()
                    cur_ptxt_info.setReadOnly(True)
                    cur_ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                    cur_ptxt_info.setPlainText(str(get_info_sheet_text(self.data_config, sheet_name)))
                    self.view.tabInfo.addTab(cur_ptxt_info, str(sheet_name))
            # Выводим общую информацию о файле
            self.view.ptxtFileInfo.setPlainText(get_info_data_config(self.data_config))
            # Устанавливаем закладки на нулевые позиции
            self._current_idx_tabs = 0
            if self.view.tabData.count() > 0:
                self.view.tabData.setCurrentIndex(0)
            if self.view.tabInfo.count() > 0:
                self.view.tabInfo.setCurrentIndex(0)
            # Активируем стек отмены
            stack = self.undo_stacks_dict.get(self._current_sheet_name)
            if stack:
                self.undo_group.setActiveStack(stack)

            # Делаем прогрессбар невидимым
            self.view.progressBar.setVisible(False)
            # Разблокируем элементы управления
            self.unblock_controls()
            # Обновляем информацию о пути к файлу
            self.view.leChoiceFile.setText(self.file_path)

            # Если есть битые строки в файле CSV или ошибки
            if bad_lines_list:
                #msg = get_str_nested_list(bad_lines_list)
                msg_list = get_str_nested_list(bad_lines_list)
                msg: str = ''
                ex_str = 'Exception: '
                skip_str = 'Skipping line'
                bad_lines: list = []
                for m in msg_list:
                    if m.startswith(ex_str):
                        msg = f'{msg}\n{m.removeprefix(ex_str).strip()}'
                    elif m.startswith(skip_str):
                        msg = f'{msg}\nВозникла ошибка в строке {m.removeprefix(skip_str).strip()}. Рекомендуется импортировать файл CSV движком  «python».'
                    else:
                        bad_lines.append(m)
                if not bad_lines:
                    QMessageBox.warning(self.view, 'Предупреждение',
                                        f'При загрузке файла получены сообщения:{msg}')
                if bad_lines and self.data_config.file_type == 'CSV':
                    msb = create_dialog_question(self.view, 'При импорте данных обнаружены битые строки. Хотите просмотреть?')
                    reply = msb.exec()
                    if reply == QMessageBox.StandardButton.Ok:
                        pass
                        # Передаем bad_lines, колонки основного датафрейма и разделитель, которым читали файл
                        #dialog = BadLinesDialog(bad_lines, list(df.columns), sep=self.data_config.csv_separator, parent=self.view)
                        #if dialog.exec() == QDialog.DialogCode.Accepted and dialog.fixed_df is not None:
                            #df = pd.concat([df, dialog.fixed_df], ignore_index=True)

        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При выводе данных в таблицу произошла ошибка:\n{e}')
        finally:
            self.view.tabData.blockSignals(False)
            self.view.tabInfo.blockSignals(False)


    ################################################
    # Загрузка файла данных (.xlsx, .xls или .csv) #
    ################################################
    def load_data(self):
        # Определяем ширину для таблиц
        self.width_table = self.view.width() - self.view.frRight.width() - 20

        # Определяем тип файла
        extension: str = self.TYPE_FILE_DICT[self.view.cbFileType.currentText()]

        self.file_path, _ = QFileDialog.getOpenFileName(self.view, f"Открыть {self.view.cbFileType.currentText()}", "", extension)
        if not self.file_path:
            return
        # Определяем размер файла в мегабайтах
        file_size_mb = os.path.getsize(self.file_path) / (1024 * 1024)
        if file_size_mb > self.app_config.parser_config.big_file_size:
            self.big_size = True
        # Определяем расширение файла
        file_ext = get_extension(self.file_path)
        # Инициализируем окно ожидания
        progress = None
        # Проверяем, что расширение файла соответствует разрешенным
        if file_ext not in (".xlsx", ".xls", ".xlsb", ".xlsm", ".csv", ".ods"):
            QMessageBox.warning(self.view, 'Предупреждение', 'Файл не соответствует разрешенным типам данных.')
            return
        try:
            # БЛОКИРУЕМ ЭЛЕМЕНТЫ УПРАВЛЕНИЯ
            set_enabled_controls(self.view, False)
            QApplication.processEvents()

            # СОХРАНЯЕМ СТАРЫЙ КОНФИГ, если он есть
            old_data_config = None
            if self.data_config is not None:
                old_data_config = self.data_config
            self.data_config = None
            engine: str = ''
            # Если расширение файла - это Excel или Ods
            if file_ext in (".xlsx", ".xls", ".xlsb", ".xlsm", ".ods"):
                # Если в настройках установлена галочка Использовать движки по умолчанию
                if self.app_config.parser_config.use_engines_default:
                    # Настройки по умолчанию с учетом размера файла
                    engine = "openpyxl"
                    engine = "xlrd" if file_ext == ".xls" and not self.big_size else "calamine"
                    if file_ext in (".xlsb", ".xlsm"):
                        engine = "calamine"
                    if file_ext == ".xlsx" and self.big_size:
                        engine = "calamine"
                    if file_ext == ".ods":
                        engine = "calamine" if self.big_size else "odf"
                    self.app_config.parser_config.excel_engine = engine
                    if self.big_size:
                        self.app_config.parser_config.search_dimension = False
                    else:
                        self.app_config.parser_config.search_dimension = True
                else:
                    key_engine = file_ext.strip('.')
                    key_engine = f'{key_engine}_engine'
                    engine: str = getattr(self.app_config.parser_config, key_engine)
                    self.app_config.parser_config.excel_engine = engine
            if file_ext == '.csv' and self.app_config.parser_config.use_engines_default:
                engine = 'pyarrow' if self.big_size else 'python'
                self.app_config.parser_config.csv_engine = engine

            # Если файл большой ВЫВОДИМ ОКНО ОЖИДАНИЯ
            if self.big_size:
                progress = QProgressDialog("Предварительный анализ файла...", "", 0, 0, self.view)
                progress.setWindowTitle("Ожидайте...")
                progress.setWindowModality(Qt.WindowModality.WindowModal)
                progress.setCancelButton(None)  # Убираем кнопку отмены
                progress.setMinimumDuration(0)  # Показывать окно мгновенно, без задержки
                progress.show()
                # Делаем задержку, чтобы прокрутить главный цикл событий и отрисовать окно
                loop = QEventLoop()
                QTimer.singleShot(100, loop.quit)
                loop.exec()

            # ПОЛУЧАЕМ self.DATA_CONFIG
            if file_ext in (".xlsx", ".xls", ".xlsb", ".xlsm", ".ods"):
                self.data_config = get_excel_info(self.file_path,
                                                  engine=self.app_config.parser_config.excel_engine,
                                                  search_dimension=self.app_config.parser_config.search_dimension)
                self.data_config.dtype = object if self.app_config.parser_config.dtype else None
            if file_ext == '.csv':
                # из обзора файла CSV
                self.data_config = get_csv_info(self.file_path, parser_config=self.app_config.parser_config)

            # Если файл пустой или не найден или self.data_config не инициализировался
            if self.data_config is not None:
                if not self.data_config.review_status:
                    QMessageBox.critical(self.view, 'Ошибка', self.data_config.message)
                    return
            else:
                QMessageBox.critical(self.view, 'Ошибка', f'Не удалось получить обзорную информацию о файле:\n{self.file_path}')
                return

            if self.data_config.file_type == 'Excel':
                # Копируем листы Excel файла в self.excel_config.all_sheets_dict
                self.data_config.old_sheets_dict = self.data_config.copy_sheets_list()

                # Если снята галочка Загружать все листы,
                # то показываем ДИАЛОГ С ВЫБОРОМ ЛИСТОВ EXCEL
                if not self.view.chbLoadAllSheets.isChecked():
                    dialog_choice_sheets = DialogChoiceSheets(parent=self.view)
                    dialog_choice_sheets_contr = DialogChoiceSheetsController(self.file_path, dialog_choice_sheets, self.data_config.sheets_dict)
                    dialog_choice_sheets.finished.connect(dialog_choice_sheets.deleteLater)
                    result_dialog = dialog_choice_sheets.exec()
                    # Если РЕЗУЛЬТАТ РАБОТЫ ДИАЛОГА ВЫБОРА ЛИСТОВ = OK
                    if result_dialog == QDialog.DialogCode.Accepted:
                        # Обновляем список листов в self.excel_config.sheets_dict
                        # (теперь в нем только выбранные листы, все листы в self.excel_config.all_sheets_dict)
                        self.data_config.sheets_dict = dialog_choice_sheets_contr.get_selected_sheets()
                    else:
                        self.unblock_controls()
                        return

            # Создаем ДИАЛОГ ПРЕДПРОСМОТРА EXCEL
            # (чтобы пользователь мог указать заголовки для листов и т.д.)
            dialog_preview_veiw = DialogPreviewView(parent=self.view)
            dialog_preview_veiw.setWindowTitle(f'Предварительный просмотр {self.file_path}')
            dialog_preview_contr = DialogPreviewController(dialog_preview_veiw, parent_width=self.view.width(),
                                                          data_config=self.data_config,
                                                          count_rows=self.app_config.parser_config.count_rows_preview)

            dialog_preview_contr.load_data_preview()

            # Подгонка ширины диалогового окна предпросмотра по ширине главного окна
            customize_window_size(self.view, dialog_preview_veiw)
            dialog_preview_veiw.finished.connect(dialog_preview_veiw.deleteLater)
            result_dialog = dialog_preview_veiw.exec()
            # Если РЕЗУЛЬТАТ РАБОТЫ ДИАЛОГА ПРЕДПРОСМОТРА = OK
            if result_dialog == QDialog.DialogCode.Accepted:
                # БЛОКИРУЕМ ЭЛЕМЕНТЫ УПРАВЛЕНИЯ (приходится делать повторно)
                set_enabled_controls(self.view, False)
                QApplication.processEvents()
                # ПОЛУЧАЕМ ДАННЫЕ ИЗ ФАЙЛА ДЛЯ ГЛАВНОГО ОКНА
                self.data_config = dialog_preview_contr.get_data_config()
                if not self.big_size:
                    all_data: dict = get_data(self.data_config,
                                              self.app_config.parser_config.count_rows,
                                              set_header=True)
                    self.output_data_tab_widget(all_data)
                else:
                    # Если файл большой, ПОКАЗЫВАЕМ ПРОГРЕССБАР И ЗАПУСКАЕМ ПОТОК
                    self.view.progressBar.setVisible(True)
                    self.view.progressBar.setValue(0)
                    self.data_loader_thread = DataLoaderThread(self.data_config,
                                                               count_rows=self.app_config.parser_config.count_rows,
                                                               set_header=True)
                    # Подключаем сигналы из потока к методам главного окна (слотам)
                    self.data_loader_thread.progress_changed.connect(self.update_progress)
                    self.data_loader_thread.loading_finished.connect(self.on_loading_complete)
                    self.data_loader_thread.loading_failed.connect(self.on_loading_error)

                    self.data_loader_thread.start()
            else:
                # Если диалог предпросмотра закрыт Cancel
                self.unblock_controls()
                # Возвращаем конфиг в изначальное состояние
                # (должен соответствовать данным в главном окне)
                if old_data_config is not None:
                    self.data_config = old_data_config
        except Exception as e:
            msg = format_read_error(e, self.file_path, engine)
            QMessageBox.critical(self.view, "Ошибка", msg)
            self.unblock_controls()
            if old_data_config is not None:
                self.data_config = old_data_config
        finally:
            self.big_size = False
            if progress is not None:
                progress.close()


    ##################################################
    # Показать диалог Настройки #
    ##################################################
    def show_setting(self):
        dialog_settings = DialogSettings(parent=self.view)
        dialog_settings_contr = DialogSettingsController(dialog_settings, self.app_config)
        dialog_settings.finished.connect(dialog_settings.deleteLater)
        if dialog_settings.exec() == QDialog.DialogCode.Accepted:
            self.app_config = dialog_settings_contr.get_app_config()


    ########################################
    # Показать диалог Редактировать строку #
    ########################################
    def show_edit_row(self):
        active_stack = self.undo_group.activeStack()
        cur_table = cast(QTableView, self.view.tabData.widget(self._current_idx_tabs))
        current_index = cur_table.currentIndex()
        # Передаём стандартный QModelIndex в контроллер
        if current_index.isValid():
            dialog_edit_row = DialogEditRow(parent=self.view)
            dialog_edit_row_contr = DialogEditRowController(dialog_edit_row, current_index, active_stack)
            dialog_edit_row_contr.fill_data_row()
            dialog_edit_row.finished.connect(dialog_edit_row.deleteLater)
            if dialog_edit_row.exec() == QDialog.DialogCode.Accepted:
                pass


    def save_to_file(self):
        if self.view.tabData.count() == 0:
            return
        file_filter = ";;".join(f"{name} {ext}" for name, ext in self.SAVE_FILE_DICT.items())
        # Вызываем диалог сохранения
        file_path, selected_filter = QFileDialog.getSaveFileName(self.view,"Сохранить файл", "",
                                                                 # Сюда можно подставить путь/имя по умолчанию, например "result.xlsx"
                                                                file_filter,
                                                                )
        if not file_path:
            return

        sheets_to_save: dict[str, pd.DataFrame] = {}
        for i in range(self.view.tabData.count()):
            sheet_name = self.view.tabData.tabText(i)
            cur_table = cast(QTableView, self.view.tabData.widget(i))
        if cur_table is not None and cur_table.model() is not None:
            cur_model = cast(DataToPandas, cur_table.model())
            sheets_to_save[sheet_name] = cur_model._data

        if not sheets_to_save:
            return

        ext = os.path.splitext(file_path)[1].lower()

        try:
            if ext in (".xlsx", ".xlsm"):
                with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
                    for sheet_name, df in sheets_to_save.items():
                        df.to_excel(writer, sheet_name=sheet_name, index=False)

            elif ext == ".ods":
                with pd.ExcelWriter(file_path, engine="odf") as writer:
                    for sheet_name, df in sheets_to_save.items():
                        df.to_excel(writer, sheet_name=sheet_name, index=False)

            elif ext == ".csv":
                sheet_name, df = next(iter(sheets_to_save.items()))
                if df is not None:
                    df.to_csv(file_path, index=False, encoding="utf-8-sig", sep=";")

            QMessageBox.information(self.view, "Успех", "Файл успешно сохранен!")

        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка сохранения", f"Не удалось сохранить файл:\n{e}")



