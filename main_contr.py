import pandas as pd
import math
import os
import threading
import time
import multiprocessing as mp
from pathlib import Path
from typing import cast, Any
from PySide6.QtCore import QObject, Qt, QThread, QTimer, Signal, Slot
from PySide6.QtWidgets import (QApplication, QDialog, QFileDialog, QMessageBox, QPlainTextEdit,
                               QTableView, QAbstractItemView)
from PySide6.QtGui import QUndoStack, QKeySequence, QUndoGroup, QCloseEvent
from choice_sheets_contr import DialogChoiceSheetsController
from data_to_pandas import DataToPandas
from preview_contr import DialogPreviewController
from setting_contr import DialogSettingsController
from edit_row_contr import DialogEditRowController
from fixed_bad_lines_contr import DialogFixedBadLinesController
from views import (DialogChoiceSheets, DialogPreviewView, MainView, DialogSettings, DialogEditRow,
                   DialogFixedBadLinesView)
from util_data import (get_csv_info, get_data, get_excel_info, get_info_data_config, parse_bad_lines_list,
                       save_data, cleaning_html_text)
from util_qt import (customize_window_size, set_model_to_table, clear_tabwidget, clear_table,
                     create_dialog_question, get_current_table)
from util_common import format_read_error, get_extension
from configs import DataConfig, AppConfig, SaveConfig
from custom_widgets import TaskStatusWidget
from io_workers import _process_target
from undo_redo import UndoRedoAddRows


############################################################
# Класс потока загрузки/выгрузки данных для больших файлов #
############################################################
class WorkerThread(QThread):
    # Сигналы для связи с главным окном
    finished_signal = Signal(dict) # Передает результат (итоговый словарь для загрузки)
    error_signal = Signal(str)
    progress_changed = Signal(int) # Передает процент выполнения (0-95)

    def __init__(self, fn, *args, file_size_mb: float = 0.0, speed_mb_s: float = 20.0, **kwargs):
        super().__init__()
        self.setObjectName(f"Worker_{fn.__name__}")
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.file_size_mb = file_size_mb
        self.speed_mb_s = speed_mb_s

        self._stop_event = threading.Event()
        self._proc_lock = threading.Lock()
        self._process: mp.Process | None = None

    ##########################################
    # Для корректного закрытия главного окна #
    ##########################################
    def stop_gracefully(self, is_closing: bool = False):
        self._stop_event.set()
        #self.blockSignals(True)
        with self._proc_lock:
            if self._process is not None and self._process.is_alive():
                self._process.terminate()
                self._process.join(timeout=0.5)


  #########################################
  # Старт процесса + симуляция прогресса  #
  #########################################
    def run(self) -> None:
        self.progress_changed.emit(0)

        # Pipe быстрее и надежнее Queue для передачи одного крупного объекта
        parent_conn, child_conn = mp.Pipe(duplex=False)

        with self._proc_lock:
            if self._stop_event.is_set():
                parent_conn.close()
                child_conn.close()
                return
            self._process = mp.Process(
                target=_process_target,
                args=(child_conn, self.fn, self.args, self.kwargs),
            )
            self._process.start()

        # Закрываем дочерний конец канала в родительском потоке (обязательно)
        child_conn.close()

        estimated_seconds = max(0.4, self.file_size_mb / self.speed_mb_s)
        start_time = time.time()
        got_result = False
        status, payload = None, None
        exit_code = None

        try:
            while not self._stop_event.is_set():
                # poll(0.1) неблокирующе ждет появления данных 0.1 сек
                if parent_conn.poll(0.1):
                    status, payload = parent_conn.recv()
                    got_result = True
                    break

                with self._proc_lock:
                    alive = self._process is not None and self._process.is_alive()

                if not alive:
                    # Страховка: процесс мог успеть положить данные в трубу и закрыться
                    # ровно в микросекунду между poll(0.1) и is_alive()
                    if parent_conn.poll(0):
                        status, payload = parent_conn.recv()
                        got_result = True
                    break

                if self.file_size_mb > 0 and not self._stop_event.is_set():
                    elapsed = time.time() - start_time
                    progress_ratio = 1.0 - math.exp(-1.6 * (elapsed / estimated_seconds))
                    current_percent = int(progress_ratio * 95)
                    self.progress_changed.emit(min(current_percent, 95))
        except (EOFError, BrokenPipeError):
            pass
        finally:
            parent_conn.close()
            with self._proc_lock:
                if self._process is not None:
                    self._process.join(timeout=0.5)
                    exit_code = self._process.exitcode

        if self._stop_event.is_set():
            return
        # Отправляем результат
        if got_result:
            if status == "ok":
                self.progress_changed.emit(95)
                self.finished_signal.emit(payload if payload is not None else {})
            else:
                self.error_signal.emit(payload)
        else:
            if exit_code == -9:
                msg = "Процесс был принудительно завершен системой из-за нехватки оперативной памяти (OOM)."
            elif exit_code in (-11, 3221225477, -1073741819):
                msg = f"Критическая ошибка памяти при чтении/записи файла (код {exit_code}). Попробуйте другой движок."
            elif exit_code is not None and exit_code != 0:
                msg = (
                    f"Рабочий процесс неожиданно завершился (код ошибки: {exit_code}). "
                    f"Возможно, не хватило оперативной памяти или файл поврежден."
                )
            else:
                msg = "Рабочий процесс неожиданно завершился без ответа."

            self.error_signal.emit(msg)


##############################
##############################
## Контроллер главного окна ##
##############################
##############################
class MainController(QObject):
    _abandoned_threads = []
    # Глубина отмены.
    UNDO_LIMIT = 30
    LOAD_FILE_DICT = {'Excel': '(*.xlsx *.xls *.xlsb *.xlsm)', 'CSV': '(*.csv)', 'Ods': '(*.ods)'}
    SAVE_FILE_DICT = {"Excel": "(*.xlsx)", "CSV": "(*.csv)", "Ods": "(*.ods)",}
    # Словарь для вычисления обновления прогрессбара
    ENGINE_SPEED_MB_PER_SEC = {
        'pyarrow': 180.0,  # CSV
        'c': 60.0,  # CSV
        'python': 20.0,  # CSV с обработкой плохих строк
        'calamine': 20.0,  # Универсальный быстрый движок для Excel (Rust)
        'pyxlsb': 30.0,  # Бинарный Excel (.xlsb)
        'xlrd': 25.0,  # Старый Excel (.xls)
        'openpyxl': 3.5,  # Стандартный движок для .xlsx (Python)
        'xlsxwriter': 5.0, # Движок на запись для .xlsx
    }
    def __init__(self, model: DataToPandas, parent=None):
        super().__init__(parent)
        self.model = model
        self.view = MainView()
        self.thread_load: WorkerThread | None = None
        self.thread_save: WorkerThread | None = None
        self.file_path: str = ''
        self.big_size: bool = False
        self.data_config: DataConfig | None = None
        self.app_config: AppConfig = AppConfig.load()
        self.status_load = TaskStatusWidget("Загрузка:", self.view.statusBar(), self.view)
        self.status_save = TaskStatusWidget("Сохранение:", self.view.statusBar(), self.view)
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
        # Автоматически обновляем текст ("Отменить...")
        self.undo_group.undoTextChanged.connect(
            lambda text: self.view.actUndo.setText(f"Отменить {text}" if text else "Отменить")
        )
        self.undo_group.redoTextChanged.connect(
            lambda text: self.view.actRedo.setText(f"Повторить {text}" if text else "Повторить")
        )

        # Следим за переключением и закрытием вкладки tabData
        self.view.tabData.currentChanged.connect(self.on_tab_data_changed)
        self.view.tabData.tabCloseRequested.connect(self.close_tab)

        # Подключаем сигнал окна к методу контроллера
        self.view.window_closing.connect(self.on_app_closing)

        # Связываем сигналы от вкладок
        self.view.tabData.currentChanged.connect(self._sync_tab_info)
        self.view.tabInfo.currentChanged.connect(self._sync_tab_data)

        # Загрузить файл
        self.view.actLoadFile.triggered.connect(self.load_data)
        # Настройки
        self.view.actShowSettings.triggered.connect(self.show_setting)
        # Редактировать строку
        self.view.actEditRow.triggered.connect(self.show_edit_row)
        # Сохранить в файл
        self.view.actSaveToFile.triggered.connect(self.save_to_file)
        # Включить режим редактирования отдельной ячейки
        self.view.actModeEditCells.triggered.connect(self.mode_edit_cells)

        # Обработчик выбора космобокса Тип файла
        self.view.cbFileType.currentTextChanged.connect(self.on_cb_file_type_changed)


    #######################
    # Имя текущей вкладки #
    #######################
    @property
    def _current_sheet_name(self) -> str:
        if self.view.tabData.count() == 0:
            return ""
        return self.view.tabData.tabText(self._current_idx_tabs)

    ##########################
    # Закрываем главное окно #
    ##########################
    def on_app_closing(self, event: QCloseEvent):
        self.app_config.save_to_json()
        try:
            if self.thread_load is not None and self.thread_load.isRunning():
                # Глушим сигналы и останавливаем таймер прогресса
                self.thread_load.stop_gracefully()
                if not self.thread_load.wait(500):
                    self._abandoned_threads.append(self.thread_load)

            if self.thread_save is not None and self.thread_save.isRunning():
                msb = create_dialog_question(self.view, 'При завершении работы прервется сохранение файла.\nВсе равно закрыть программу?')
                msb.setDefaultButton(QMessageBox.StandardButton.Cancel)
                if  msb.exec() == QMessageBox.StandardButton.Cancel:
                    # Отменяем закрытие окна
                    event.ignore()
                    return
                # Повторно проверяем, не успел ли файл сохраниться, пока висело окно вопроса
                if self.thread_save.isRunning():
                    self.thread_save.stop_gracefully()
                if not self.thread_save.wait(500):
                    self._abandoned_threads.append(self.thread_save)
            # Если проверки пройдены - закрываем окно
            event.accept()
        except Exception as e:
            print(f'При завершении программы произошла ошибка:{e}')
            event.accept()

    #########################
    # Смена вкладки tabData #
    #########################
    def on_tab_data_changed(self, index: int):
        sheet_name = self.view.tabData.tabText(index)
        # При смене вкладки переключаем активный стек в QUndoGroup
        stack = self.undo_stacks_dict.get(sheet_name)
        # Если вкладок нет (index == -1), передастся None, и кнопки Undo/Redo сами станут серыми
        if stack:
            self.undo_group.setActiveStack(stack)


    ############################
    # Закрытие вкладки tabData #
    ############################
    def close_tab(self, index: int):
        # Пока не используется. В дальнейшем сделать вопрос о закрытии (и галочку в настройках: спрашивать)
        # Очистка памяти при закрытии вкладки.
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


    ##########################################################
    # Обработка сигнала от потока WorkerThread для load_data #
    ##########################################################
    @Slot(dict)
    def on_loading_complete(self, result: dict):
        # Отправляем данные в функцию вывода на закладки QTabWidget
        # после небольшой задержки на перерисовку
        QTimer.singleShot(50, lambda: self.output_data_tab_widget(all_data=result))


    ###################################################
    # Обработка сигнала об ошибке потока WorkerThread #
    ###################################################
    @Slot(str)
    def on_thread_error(self, error_msg: str):
        QMessageBox.critical(self.view, 'Ошибка', error_msg)


    ######################################################
    # Обработка сигнала сохранения данных в файл         #
    # (используется и для потока и для маленьких файлов) #
    ######################################################
    @Slot(dict)
    def on_save_finished(self, result: dict) -> None:
        self.status_save.setVisible(False)
        result_save: bool = result['result_save']
        file_path: str = result['file_path']
        error: Exception = result['error']
        file_name = os.path.basename(file_path)
        msg = f"Файл {file_name} успешно сохранен." if result_save else f"Не удалось сохранить файл {file_name}."
        self.view.statusBar().showMessage(msg, 10000)
        if not result_save and error is not None:
            msg = format_read_error(error, file_path, '')
            QMessageBox.critical(self.view, 'Ошибка', msg)


    ############################
    # Вывод данных на закладки #
    ############################
    def output_data_tab_widget(self, all_data: dict):
        try:
            QApplication.restoreOverrideCursor()
            # Делаем прогрессбар невидимым
            self.status_load.setVisible(False)

            if not all_data or not all_data.get('data') or not all_data.get('data_config'):
                QMessageBox.critical(self.view, 'Ошибка', f'Не удалось загрузить данные из файла:\n{self.file_path}')
                return

            # Если данные в tabData уже есть предлагаем сохранить
            cur_table = get_current_table(self.view.tabData, self._current_idx_tabs)
            if cur_table is not None:
                msb = create_dialog_question(self.view, ('При выгрузке данных в таблицу, все текущие данные будут потеряны.\n'
                                                         'Запустить процесс сохранения?'))
                if msb.exec() == QMessageBox.StandardButton.Ok:
                    self.save_to_file()

            bad_lines_list: list[list[Any]] = [[]]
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
                    r, c = df.shape[0], df.shape[1]
                    cur_ptxt_info.setPlainText(f'Загруженное количество строк: {r}, колонок: {c}.')
                    self.view.tabInfo.addTab(cur_ptxt_info, str(sheet_name))
            # Выводим общую информацию о файле
            info_dict = get_info_data_config(self.data_config)
            self.view.ptxtFileInfo.setPlainText(info_dict['file_info'])
            self.view.ptxtFileInfo.setVisible(True)
            if info_dict['macros'] !='':
                self.view.lbMacros.setText(info_dict['macros'])
                self.view.lbMacros.setVisible(True)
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

            # Обновляем информацию о пути к файлу
            self.view.leChoiceFile.setText(self.file_path)
            self.view.statusBar().showMessage(f"Файл {self.data_config.file_name} успешно загружен.", 10000)

            # Если ЕСТЬ БИТЫЕ СТРОКИ в файле CSV или ОШИБКИ в любом файле
            if bad_lines_list:
                parse_dict = parse_bad_lines_list(bad_lines_list)
                msg = parse_dict['msg']
                bad_lines = parse_dict['bad_lines']

                # Если при загрузке были пойманы ошибки
                if msg:
                    QMessageBox.warning(self.view, 'Предупреждение', msg)

                # Если есть БИТЫЕ СТРОКИ CSV, пойманные движком python
                if bad_lines and self.data_config.file_type == 'CSV' and self.data_config.engine == 'python':
                    cur_ptxt_info.appendPlainText(f'Обнаружено битых строк: {len(bad_lines)}.')
                    msd = create_dialog_question(self.view, 'При импорте данных обнаружены битые строки. Попробовать исправить?')
                    result_msd = msd.exec()
                    if result_msd == QMessageBox.StandardButton.Ok:
                        text = "\n".join(
                                          self.data_config.csv_separator.join(nested)
                                          for nested in bad_lines
                                        )
                        #text = ''
                        #for nested in bad_lines:
                        #    row_str = self.data_config.csv_separator.join(nested)
                        #    text = f'{text}\n{row_str}'

                        # Пробуем ИСПРАВИТЬ БИТЫЕ СТРОКИ (удаляем html-сущности)
                        bad_lines_fixed: dict | None = cleaning_html_text(text, self.data_config)
                        if bad_lines_fixed is None or bad_lines_fixed.get('data') is None:
                            # Если НЕ УДАЛОСЬ ИСПРАВИТЬ ни одной битой строки
                            msd_raw_edit = create_dialog_question(self.view, ('Битые строки не удалось исправить.\n'
                                                                              'Перейти в режим просмотра и ручного редактирования?'))
                            if msd_raw_edit.exec() == QMessageBox.StandardButton.Ok:
                                # Получаем словарь по результатам ручного исправления
                                bad_lines_fixed: dict | None = self.show_edit_row(sep=self.data_config.csv_separator,
                                                bad_lines=bad_lines,
                                                mode='bad_lines')
                                # Если в ручном режиме ничего не исправлено, то выходим
                                if not bad_lines_fixed or not bad_lines_fixed.get('data'):
                                    cur_ptxt_info.appendPlainText('Битые строки проигнорированы.')
                                    return
                        # Если удалось исправить хотя бы одну битую строку (программно или вручную)
                        # Показываем ДИАЛОГ Результат исправления битых строк
                        if bad_lines_fixed:
                            data_fixed: pd.DataFrame = bad_lines_fixed['data']
                            new_bad_lines_list: list | None = bad_lines_fixed['bad_lines_list']
                        dialog_corrected_bad_lines_view = DialogFixedBadLinesView(parent=self.view)
                        dialog_corrected_bad_lines_contr = DialogFixedBadLinesController(dialog_corrected_bad_lines_view,
                                                                                                parent_width=self.view.width(),
                                                                                                data_config=self.data_config,
                                                                                                df=data_fixed,
                                                                                                bad_lines_list=bad_lines,
                                                                                                new_bad_lines_list=new_bad_lines_list,
                                                                                                parent=dialog_corrected_bad_lines_view,
                                                                                                )
                        customize_window_size(self.view, dialog_corrected_bad_lines_view, percent_height=60)
                        dialog_corrected_bad_lines_contr.show_data(len(bad_lines))
                        result_dialog = dialog_corrected_bad_lines_view.exec()
                        if result_dialog == QDialog.DialogCode.Accepted:
                            df_fixed = dialog_corrected_bad_lines_contr.get_fixed_data()
                            if df_fixed is not None and not df_fixed.empty and cur_table is not None:
                                # Объединяем основной датафрейм с исправленными строками
                                cur_model = cast(DataToPandas, cur_table.model())
                                # Создаем команду добавления строк
                                cmd = UndoRedoAddRows(
                                                      cur_model,
                                                      df_fixed,
                                                      description=f"Добавление исправленных битых строк ({df_fixed.shape[0]})",
                                                      info_widget=cur_ptxt_info,
                                                      )
                                if stack is not None:
                                    stack.push(cmd)
                                else:
                                    cmd.redo()
                                df = cur_model._data
                    if result_msd == QMessageBox.StandardButton.Cancel or result_dialog == QDialog.DialogCode.Rejected:
                        cur_ptxt_info.appendPlainText('Битые строки проигнорированы.')
                        QMessageBox.warning(self.view, 'Предупреждение', 'Битые строки проигнорированы.\n'
                                                                          'Чтобы вернуться к ним нужно загрузить файл заново.')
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
        extension: str = self.LOAD_FILE_DICT[self.view.cbFileType.currentText()]
        if self.app_config.common.open_last_dir:
            default_dir = self.app_config.common.last_dir
        else:
            default_dir = self.app_config.common.default_load_dir
        if not Path(default_dir).is_dir() and not Path(default_dir).is_symlink():
            default_dir = ''
        # Диалог выбора файла
        self.file_path, _ = QFileDialog.getOpenFileName(self.view, f"Открыть {self.view.cbFileType.currentText()}", default_dir, extension)
        if not self.file_path:
            return
        if self.file_path:
            self.app_config.common.last_dir = str(Path(self.file_path).parent)
            self.app_config.save_to_json

        # Определяем расширение файла
        file_ext = get_extension(self.file_path)
        # Проверяем, что расширение файла соответствует разрешенным
        if file_ext not in (".xlsx", ".xls", ".xlsb", ".xlsm", ".csv", ".ods"):
            QMessageBox.warning(self.view, 'Предупреждение', 'Файл не соответствует разрешенным типам данных.')
            return

        self.big_size = False
        # Определяем размер файла в мегабайтах
        file_size_mb = os.path.getsize(self.file_path) / (1024 * 1024)
        try:
            # СОХРАНЯЕМ СТАРЫЙ КОНФИГ, если он есть
            old_data_config = None
            if self.data_config is not None:
                old_data_config = self.data_config
            self.data_config = None
            engine: str = ''
            # Если расширение файла - это Excel или Ods
            if file_ext in (".xlsx", ".xls", ".xlsb", ".xlsm", ".ods"):
                if file_size_mb > self.app_config.parser.big_excel_size:
                    self.big_size = True
                # Если в настройках установлена галочка Использовать движки по умолчанию
                if self.app_config.parser.use_engines_default:
                    # Настройки по умолчанию с учетом размера файла
                    engine = "openpyxl"
                    engine = "xlrd" if file_ext == ".xls" and not self.big_size else "calamine"
                    if file_ext in (".xlsb", ".xlsm"):
                        engine = "calamine"
                    if file_ext == ".xlsx" and self.big_size:
                        engine = "calamine"
                    if file_ext == ".ods":
                        engine = "calamine" if self.big_size else "odf"
                    self.app_config.parser.excel_engine = engine
                    if self.big_size:
                        self.app_config.parser.search_dimension = False
                else:
                    key_engine = file_ext.strip('.')
                    key_engine = f'{key_engine}_engine'
                    engine: str = getattr(self.app_config.parser, key_engine)
                    self.app_config.parser.excel_engine = engine
            else:
                if file_size_mb > 1.5*self.app_config.parser.big_excel_size:
                    self.big_size = True
                if self.app_config.parser.use_engines_default:
                    engine = 'pyarrow' if self.big_size else 'python'
                    self.app_config.parser.csv_engine = engine

            # Меняем курсор на ожидание
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)

            # ПОЛУЧАЕМ self.DATA_CONFIG
            if file_ext in (".xlsx", ".xls", ".xlsb", ".xlsm", ".ods"):
                self.data_config = get_excel_info(self.file_path,
                                                  engine=self.app_config.parser.excel_engine,
                                                  search_dimension=self.app_config.parser.search_dimension)
                self.data_config.dtype = object if self.app_config.parser.dtype else None
            if file_ext == '.csv':
                # из обзора файла CSV
                self.data_config = get_csv_info(self.file_path, parser_config=self.app_config.parser)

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
                    QApplication.restoreOverrideCursor()
                    result_dialog = dialog_choice_sheets.exec()
                    # Если РЕЗУЛЬТАТ РАБОТЫ ДИАЛОГА ВЫБОРА ЛИСТОВ = OK
                    if result_dialog == QDialog.DialogCode.Accepted:
                        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
                        # Обновляем список листов в self.excel_config.sheets_dict
                        # (теперь в нем только выбранные листы, все листы в self.excel_config.all_sheets_dict)
                        self.data_config.sheets_dict = dialog_choice_sheets_contr.get_selected_sheets()
                    else:
                        return

            # Создаем ДИАЛОГ ПРЕДПРОСМОТРА EXCEL
            # (чтобы пользователь мог указать заголовки для листов и т.д.)
            dialog_preview_veiw = DialogPreviewView(parent=self.view)
            dialog_preview_veiw.setWindowTitle(f'Предварительный просмотр {self.file_path}')
            dialog_preview_contr = DialogPreviewController(dialog_preview_veiw, parent_width=self.view.width(),
                                                          data_config=self.data_config,
                                                          count_rows=self.app_config.parser.count_rows_preview,
                                                          parent=dialog_preview_veiw)

            dialog_preview_contr.load_data_preview()
            # Подгонка ширины диалогового окна предпросмотра по ширине главного окна
            customize_window_size(self.view, dialog_preview_veiw)
            QApplication.restoreOverrideCursor()
            result_dialog = dialog_preview_veiw.exec()
            # Если РЕЗУЛЬТАТ РАБОТЫ ДИАЛОГА ПРЕДПРОСМОТРА = OK
            if result_dialog == QDialog.DialogCode.Accepted:
                # ПОЛУЧАЕМ ДАННЫЕ ИЗ ФАЙЛА ДЛЯ ГЛАВНОГО ОКНА
                self.data_config = dialog_preview_contr.get_data_config()
                if not self.big_size:
                    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
                    all_data: dict = get_data(self.data_config,
                                              self.app_config.parser.count_rows,
                                              set_header=True)
                    self.output_data_tab_widget(all_data)
                else:
                    # Если файл большой
                    speed = self.ENGINE_SPEED_MB_PER_SEC.get(engine, 20.0)
                    estimated_seconds = int(max(0.4, file_size_mb / speed) * 10)
                    self.view.statusbar.showMessage(f'Примерное время загрузки {estimated_seconds} сек')
                    # ПОКАЗЫВАЕМ ПРОГРЕССБАР И ЗАПУСКАЕМ ПОТОК
                    self.status_load.setVisible(True)
                    self.thread_load = WorkerThread(get_data, self.data_config,
                                                           self.app_config.parser.count_rows,
                                                           set_header=True,
                                                           file_size_mb = file_size_mb, speed_mb_s = speed,
                                                           )
                    # Подключаем сигналы из потока к методам главного окна (слотам)
                    self.thread_load.finished_signal.connect(self.on_loading_complete)
                    self.thread_load.error_signal.connect(self.on_thread_error)
                    self.thread_load.progress_changed.connect(self.status_load.progressBar.setValue)
                    # Подключаемся к встроенному сигналу завершения потока
                    self.thread_load.finished.connect(self.thread_load.deleteLater)
                    self.thread_load.finished.connect(lambda t=self.thread_load: setattr(self, "thread_load", None)
                                                             if self.thread_load is t
                                                             else None )

                    self.thread_load.start()
            else:
                # Возвращаем конфиг в изначальное состояние
                # (должен соответствовать данным в главном окне)
                if old_data_config is not None:
                    self.data_config = old_data_config
        except Exception as e:
            msg = format_read_error(e, self.file_path, engine)
            QMessageBox.critical(self.view, "Ошибка", msg)
            if old_data_config is not None:
                self.data_config = old_data_config
        finally:
            QApplication.restoreOverrideCursor()


    ##################################################
    # Показать диалог Настройки #
    ##################################################
    def show_setting(self):
        dialog_settings = DialogSettings(parent=self.view)
        dialog_settings_contr = DialogSettingsController(dialog_settings, self.app_config, dialog_settings)
        if dialog_settings.exec() == QDialog.DialogCode.Accepted:
            self.app_config = dialog_settings_contr.get_app_config()


    ########################################
    # Показать диалог Редактировать строку #
    ########################################
    def show_edit_row(self, sep: str | None = None, bad_lines: list [list] | None = None, mode: str = 'edit_row') -> dict | None:
        cur_table = get_current_table(self.view.tabData, self._current_idx_tabs)
        if cur_table is None:
            return
        model = cur_table.model()
        if model is None:
            return
        active_stack = self.undo_group.activeStack()
        if mode == 'bad_lines' and not cur_table.hasFocus():
            cur_table.setFocus()
            index = model.index(0,0)
            cur_table.setCurrentIndex(index)

        current_index = cur_table.currentIndex()
        # Передаём стандартный QModelIndex в контроллер
        if current_index is not None and current_index.isValid():
            dialog_edit_row = DialogEditRow(parent=self.view)
            if mode == 'bad_lines':
                dialog_edit_row.setWindowTitle('Редактирование битых строк')
            dialog_edit_row_contr = DialogEditRowController(dialog_edit_row,
                                                            row_index=current_index,
                                                            parent = dialog_edit_row,
                                                            sep = sep,
                                                            bad_lines = bad_lines,
                                                            mode = mode,
                                                            undo_stack=active_stack if mode=='edit_row' else None,
                                                            )
            dialog_edit_row_contr.fill_data_row()
            if mode == 'bad_lines':
                customize_window_size(self.view, dialog_edit_row, percent_width=95, percent_height=50)
            if dialog_edit_row.exec() == QDialog.DialogCode.Accepted and mode == 'bad_lines':
                return dialog_edit_row_contr.get_fixed_data()
        else:
            return


    #####################
    # Сохранение в файл #
    #####################
    def save_to_file(self):
        # Проверяем что вообще есть данные
        cur_table = get_current_table(self.view.tabData, self._current_idx_tabs)
        if cur_table is None:
            return

        file_filter = ";;".join(f"{name} {ext}" for name, ext in self.SAVE_FILE_DICT.items())

        if self.app_config.common.open_last_dir:
            default_dir = self.app_config.common.last_dir
        else:
            default_dir = self.app_config.common.default_save_dir
        if not Path(default_dir) and not Path(default_dir).is_symlink():
            default_dir = ''
        # Вызываем диалог сохранения
        file_path, selected_filter = QFileDialog.getSaveFileName(self.view,"Сохранить файл", default_dir,
                                                                file_filter,)
        if not file_path:
            return
        if self.file_path:
            self.app_config.common.last_dir = str(Path(self.file_path).parent)
            self.app_config.save_to_json

        file_ext = os.path.splitext(file_path)[1].lower()

        sheets_dict: dict[str, pd.DataFrame] = {}
        CHUNK_SIZE = 1048500
        for i in range(self.view.tabData.count()):
            sheet_name = self.view.tabData.tabText(i)
            cur_table = cast(QTableView, self.view.tabData.widget(i))
            if cur_table is not None and cur_table.model() is not None:
                cur_model = cast(DataToPandas, cur_table.model())
                if file_ext == '.csv' or cur_model.rowCount() < CHUNK_SIZE:
                    sheets_dict[sheet_name] = cur_model._data
                else:
                    # Если в таблице строк больше CHUNK_SIZE
                    for part_num, start_row in enumerate(range(0, cur_model.rowCount(), CHUNK_SIZE), start=1):
                        chunk_df = cur_model._data.iloc[start_row : start_row + CHUNK_SIZE]
                        # Имя листа в Excel не должно быть длиннее 31 символа
                        cur_sheet_name = f"{sheet_name[:22]}_part{part_num}"
                        sheets_dict[cur_sheet_name] = chunk_df
        if not sheets_dict:
            return

        # Готовим save_config
        save_config: SaveConfig = self.app_config.save
        save_config.file_path = file_path
        if file_ext == '.xlsx':
            key_engine = file_ext.strip('.')
            key_engine = f'{key_engine}_engine_save'
            engine: str = getattr(self.app_config.save, key_engine)
        elif file_ext == '.ods':
            engine = 'odf'
        else:
            engine = ''
        save_config.engine = engine

        # Определяем примерный размер файла
        total_bytes = sum(df.memory_usage(deep=True).sum() for df in sheets_dict.values())
        file_size_mb = total_bytes / (1024 * 1024)
        big_size_save = self.app_config.save.big_excel_size_save
        if file_ext == '.csv':
            big_size_save = 5*big_size_save
        try:
            if file_size_mb<big_size_save:
                result_save = save_data(sheets_dict, save_config,)
                self.on_save_finished(result_save)
            else:
                # Если файл большой
                speed = speed = self.ENGINE_SPEED_MB_PER_SEC.get(engine, 20.0)
                estimated_seconds = int(max(0.4, file_size_mb / speed) * 10)
                self.view.statusbar.showMessage(f'Примерное время загрузки {estimated_seconds} сек')
                # ПОКАЗЫВАЕМ ПРОГРЕССБАР И ЗАПУСКАЕМ ПОТОК
                self.status_save.setVisible(True)
                self.thread_save = WorkerThread(save_data, sheets_dict, save_config,
                                                        file_size_mb=file_size_mb, speed_mb_s = speed,
                                                        )
                # Подключаем сигналы из потока к методам главного окна (слотам)
                self.thread_save.finished_signal.connect(self.on_save_finished)
                self.thread_save.error_signal.connect(self.on_thread_error)
                self.thread_save.progress_changed.connect(self.status_save.progressBar.setValue)
                self.thread_save.finished.connect(self.thread_save.deleteLater)
                self.thread_save.finished.connect(lambda t=self.thread_save: setattr(self, "thread_save", None)
                                                            if self.thread_save is t
                                                            else None )

                self.thread_save.start()
        except Exception as e:
            QMessageBox.critical(self.view, "Ошибка сохранения", f"Не удалось сохранить файл:\n{e}")
        finally:
            pass


    ########################################
    # Режим редактирования отдельных ячеек #
    ########################################
    def mode_edit_cells(self, checked: bool):
        # Проверяем что вообще есть данные
        cur_table = get_current_table(self.view.tabData, self._current_idx_tabs)
        if cur_table is None:
            self.view.actModeEditCells.setChecked(False)
            return
        if checked:
            # Включаем редактирование по двойному клику, клавише Enter/F2 и т.д.
            triggers = (
                QAbstractItemView.EditTrigger.DoubleClicked
                | QAbstractItemView.EditTrigger.EditKeyPressed
                | QAbstractItemView.EditTrigger.AnyKeyPressed
            )
        else:
            triggers = QAbstractItemView.EditTrigger.NoEditTriggers
        for table in self.view.tabData.findChildren(QTableView):
                table.setEditTriggers(triggers)
