import os
from pathlib import Path
from typing import cast, Any
from collections.abc import Callable
import io
import csv
from collections import defaultdict

import pandas as pd
from PySide6.QtCore import QObject, Qt, QTimer, Slot, QSignalBlocker
from PySide6.QtWidgets import (QApplication, QDialog, QFileDialog, QMessageBox, QPlainTextEdit,
                               QTableView, QAbstractItemView,
                               )
from PySide6.QtGui import QUndoStack, QKeySequence, QUndoGroup, QCloseEvent, QUndoCommand

from controllers.choice_sheets_contr import DialogChoiceSheetsController
from core.data_to_pandas import DataToPandas
from controllers.preview_contr import DialogPreviewController
from controllers.setting_contr import DialogSettingsController
from controllers.edit_row_contr import DialogEditRowController
from controllers.insert_row_contr import DialogInsertRowController
from controllers.fixed_bad_lines_contr import DialogFixedBadLinesController
from core.main_view import MainView
from core.views import (DialogChoiceSheets, DialogPreviewView, DialogSettings, DialogEditRow,
                   DialogFixedBadLinesView, DialogInsertRow,
                   )
from core.util_data import (get_csv_info, get_data, get_excel_info, get_info_data_config, parse_bad_lines_list,
                       save_data, cleaning_html_text,
                       )
from core.util_qt import (customize_window_size, set_model_to_table, clear_tabwidget, clear_table,
                     create_dialog_question, get_current_table, calc_height_dialog, get_current_ptxt,
                     get_selected_rows, get_selected_cols, set_equal_interactive_columns, get_order_cols_view,
                     )
from core.util_common import format_read_error, get_extension, get_unique_path, normalize_excel_path, normalize_save_path
from core.util_transform import create_mask, apply_mask_to_table
from core.configs import DataConfig, AppConfig, SaveConfig
from core.custom_widgets import TaskStatusWidget
from core.undo_redo import (UndoRedoAddRows, UndoRedoInsertRowAbove, UndoRedoDeleteRows, UndoRedoDeleteColumns,
                       UndoRedoUpdateCellsScalar, UndoRedoInsertColumnCategory, UndoRedoFfill,
                       )
from core.io_workers import WorkerThread


# region Контроллер главного окна
# ===============================

class MainController(QObject):
    _abandoned_threads = []
    # Глубина отмены
    UNDO_LIMIT = 30
    LOAD_FILE_DICT = {'Excel': '(*.xlsx *.xls *.xlsb *.xlsm)', 'CSV': '(*.csv)', 'ODS': '(*.ods)'}
    SAVE_FILE_DICT = {"Excel": "(*.xlsx)", "CSV": "(*.csv)", "ODS": "(*.ods)"}
    # Словарь для вычисления обновления прогрессбара
    ENGINE_SPEED_MB_PER_SEC = {
        'pyarrow': 100.0,       # CSV
        'c': 40.0,              # CSV
        'python': 10.0,         # CSV с обработкой плохих строк
        'calamine': 20.0,       # Универсальный быстрый движок для Excel (Rust)
        'pyxlsb': 30.0,         # Бинарный Excel (.xlsb)
        'xlrd': 25.0,           # Старый Excel (.xls)
        'openpyxl': 3.5,        # Стандартный движок для .xlsx (Python)
        'xlsxwriter': 5.0,      # Движок только на запись для .xlsx
        'odf': 2.0,             # ODS
    }

    def __init__(self, model: DataToPandas, parent=None):
        super().__init__(parent)
        self.model = model
        self.view = MainView()
        self.thread_load: WorkerThread | None = None
        self.thread_save: WorkerThread | None = None
        self.file_path: str = ''
        self.data_config: DataConfig | None = None
        self.app_config: AppConfig = AppConfig.load()
        self.status_load = TaskStatusWidget("Загрузка:", self.view.statusBar(), self.view)
        self.status_save = TaskStatusWidget("Сохранение:", self.view.statusBar(), self.view)
        # Ширина для настройки отображения таблиц с данными
        self.width_table: int = 0
        # Текущий индекс вкладок с данными и информацией
        self._current_idx_tabs = 0
        # Файл большой (для сохранения)
        self.big_size = False
        # Словарь датафреймов {имя_листа | file_name: df}
        self.df_dict: defaultdict[str, pd.DataFrame] = defaultdict(pd.DataFrame)

        # Отмена действий
        # Создаём единую группу стеков отмены для главного окна
        self.undo_group = QUndoGroup(self.view)
        # Привязываем actUndo и actRedo из Qt Designer к undo_group
        self.view.actUndo.triggered.connect(self.undo_group.undo)
        self.view.actUndo.setShortcuts(QKeySequence.StandardKey.Undo)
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
        self.view.tabData.tabCloseRequested.connect(self.close_tab)
        self.view.tabData.currentChanged.connect(self._sync_tab_info)
        self.view.tabInfo.currentChanged.connect(self._sync_tab_data)

        # Подключаем сигнал закрытия окна к методу контроллера
        self.view.window_closing.connect(self.on_app_closing)

        # Обработчики action
        # I/O
        self.view.actLoadFile.triggered.connect(self.load_data)
        self.view.actSaveToFile.triggered.connect(self.save_to_file)
        self.view.actLoadDf.triggered.connect(self.load_df)
        self.view.actSaveDf.triggered.connect(self.save_df)
        self.view.cbFileType.currentTextChanged.connect(self.on_cb_file_type_changed)
        # Настройки
        self.view.actShowSettings.triggered.connect(self.show_setting)
        # Ручное редактирование
        self.view.actModeHandEdit.triggered.connect(self.mode_hand_edit)
        self.view.actEditRow.triggered.connect(self.show_edit_row)
        self.view.actInsertRowAbove.triggered.connect(self.insert_row_above)
        self.view.actInsertRowEnd.triggered.connect(self.insert_row_end)
        self.view.actUnselect.triggered.connect(self.unselect)
        self.view.actDeleteSelected.triggered.connect(self.delete_selected)
        self.view.cbSelectMode.currentIndexChanged.connect(self.on_cb_select_mode_changed)
        # Трансформация
        self.view.cbChooseTransform.currentTextChanged.connect(self.on_cb_choose_transform_changed)
        self.view.btnApplyTransform.clicked.connect(self.on_apply_transform_clicked)
        self.transform_dict: dict[str, tuple[Callable, str]] = {
            '': (self.transform_empty, 'Выберите действие в выпадающем списке.'),
            'Выделить категории': (self.transform_categories, 'Укажите исходную колонку. '
                                                              'Если в строке в выбранной колонке одна ячейка'
                                                              ' — её значение присваивается как категория.'),
            'Заполнить пустоты предыдущим': (self.transform_ffill_emptys, 'Выделите колонки, в которых нужно заполнить '
                                                                    'пустоты предыдущими значениями, или поставьте '
                                                                    'галочку «Для всей таблицы».'),
                                                              }

        # Виджеты ручного редактирования
        self.HAND_EDIT_WIDGETS = (self.view.actEditRow, self.view.actInsertRowAbove, self.view.actInsertRowEnd)
        self.view.cbChooseTransform.addItems(list(self.transform_dict.keys()))

    # Имя текущей вкладки
    # ===================
    @property
    def _current_sheet_name(self) -> str:
        if self.view.tabData.count() == 0:
            return ""
        return self.view.tabData.tabText(self._current_idx_tabs)

    # Текущая модель
    # ==============
    @property
    def _current_model(self) -> DataToPandas | None:
        if self._current_table is None:
            return None
        return cast(DataToPandas, self._current_table.model())

    @property
    def _current_table(self) -> QTableView | None:
        return get_current_table(self.view.tabData, self._current_idx_tabs)

    # Закрываем главное окно
    # ======================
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

# endregion

    # region Вкладки, изменение размерности
    # =====================================

    # Смена вкладки tabData
    # =====================
    def on_tab_data_changed(self, index: int):
        table = get_current_table(self.view.tabData, index)
        if table is not None:
            model = cast(DataToPandas, table.model())
            self.update_model_size_info(model)
            # При смене вкладки переключаем активный стек в QUndoGroup
            stack = model.undo_stack
            # Если вкладок нет (index == -1), передастся None, и кнопки Undo/Redo сами станут серыми
            if stack is not None:
                self.undo_group.setActiveStack(stack)
            else:
                self.undo_group.setActiveStack(None)  # type: ignore[arg-type]

    # Синхронизация вкладок
    # =====================
    def _sync_tab_info(self, index: int):
        self._current_idx_tabs = index
        # Блокируем сигналы второго таба, чтобы он не вызывал обратное переключение
        with QSignalBlocker(self.view.tabInfo):
            self.view.tabInfo.setCurrentIndex(index)
        self.on_tab_data_changed(index)

    def _sync_tab_data(self, index: int):
        self._current_idx_tabs = index
        # Блокируем сигналы первого таба, чтобы избежать рекурсии
        with QSignalBlocker(self.view.tabData):
            self.view.tabData.setCurrentIndex(index)
        self.on_tab_data_changed(index)

    # Закрытие вкладки tabData
    # ========================
    def close_tab(self, index: int):
        # На переспективу. В дальнейшем сделать вопрос о закрытии (и галочку в настройках: спрашивать)
        # Очистка памяти при закрытии вкладки
        cur_table = get_current_table(self.view.tabData, index)
        if cur_table is None:
            return
        clear_table(cur_table)
        self.view.tabData.removeTab(index)
        self.view.tabInfo.removeTab(index)

    # Подключаем сигналы для моделей на изменение размерности
    # =======================================================
    def _connect_model_change_size(self, model: DataToPandas):
        for sig in (
                    model.rowsInserted,
                    model.rowsRemoved,
                    model.columnsInserted,
                    model.columnsRemoved,
                    model.modelReset,
                    model.layoutChanged,
                ):
            sig.connect(self.on_change_table_size)
            self.update_model_size_info(model)

    # Ручное обновление информации о размерности таблицы
    # ==================================================
    def update_model_size_info(self, model):
        model = cast(DataToPandas, model)
        self.view.lbRowCount.setText(f'Количество строк: {model.rowCount()}')
        self.view.lbColumnCount.setText(f'Количество колонок: {model.columnCount()}')

    # endregion

    # region Сигналы
    # ==============

    # Сигнал от потока WorkerThread для load_data
    # ===========================================
    @Slot(dict)
    def on_loading_complete(self, result: dict):
        # Отправляем данные в функцию вывода на закладки QTabWidget
        # после небольшой задержки на перерисовку
        QTimer.singleShot(200, lambda: self.output_data_tab_widget(all_data=result))

    # Сигнал об ошибке потока WorkerThread
    # ====================================
    @Slot(str)
    def on_thread_error(self, error_msg: str):
        QMessageBox.critical(self.view, 'Ошибка', error_msg)

    # Сигнал от потока WorkerThread для save_to_file
    # ==============================================
    @Slot(dict)
    def on_save_finished(self, result: dict) -> None:
        self.status_save.setVisible(False)
        self.save_finished(result)

    # Сигналы об изменении размерности таблицы
    # ========================================
    @Slot(int)
    def on_change_table_size(self) -> None:
        model = self.sender()
        model = cast(DataToPandas, model)
        self.view.lbRowCount.setText(f'Количество строк: {model.rowCount()}')
        self.view.lbColumnCount.setText(f'Количество колонок: {model.columnCount()}')

    # Сигнал от заголовка таблицы об изменении количества колонок
    # ===========================================================
    def on_change_cols_count(self, table: QTableView, new_count_cols: int) -> None:
        if self.app_config.common.auto_fit_columns and new_count_cols>0:
            set_equal_interactive_columns(table, new_count_cols, self.width_table)

    # endregion

    # region Вывод данных на закладки
    # ===============================
    def output_data_tab_widget(self, all_data: dict):
        #QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        QApplication.restoreOverrideCursor()
        try:
            count_duplicated = 0
            # Делаем прогрессбар невидимым
            self.status_load.setVisible(False)

            if not all_data or not all_data.get('data') or not all_data.get('data_config'):
                QMessageBox.critical(self.view, 'Ошибка', f'Не удалось загрузить данные из файла:\n{self.file_path}')
                return

            bad_lines_list: list[list[Any]] = [[]]
            if all_data.get('bad_lines_list'):
                bad_lines_list = all_data['bad_lines_list']
            # Получаем ОСНОВНЫЕ ДАННЫЕ ИЗ ФАЙЛА
            # в виде словаря {имя листа | имя файла: df}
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
                # Создание масок для удаления дублей шапок
                mask = None
                header_words = self.data_config.headers_words.get(sheet_name, None)
                if header_words is not None:
                    mask = create_mask(df, header_words)
                    self.view.ptxtFileInfo.setPlainText(str(mask))
                # Создаём личный стек отмены для этой вкладки
                stack = QUndoStack(self.undo_group)
                stack.setUndoLimit(self.UNDO_LIMIT)
                # Создаем таблицу и устанавливаем модель
                cur_table = set_model_to_table(df,
                                               self.width_table,
                                               undo_stack=stack,
                                               mask=mask,
                                               select_row=True,
                                               )
                if cur_table is not None:
                    cur_model = cast(DataToPandas, cur_table.model())
                    header = cur_table.horizontalHeader()
                    # Подключаемся к сигналу изменения количества колонок в заголовке
                    header.sectionCountChanged.connect(lambda _, new_count, t=cur_table: self.on_change_cols_count(t, new_count))

                    header_row_duplicated = 0
                    # Если есть маска для шапок
                    if mask is not None:
                        header_row_duplicated = apply_mask_to_table(cur_table, mask)
                        count_duplicated = count_duplicated + header_row_duplicated
                    # Подключаем сигналы к каждой модели для отображения размерности (количество строк, колонок)
                    self._connect_model_change_size(cur_model)
                    self.view.tabData.addTab(cur_table, str(sheet_name))
                    # Создание закладок для информации
                    cur_ptxt_info = QPlainTextEdit()
                    cur_ptxt_info.setReadOnly(True)
                    cur_ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                    r, c = df.shape[0], df.shape[1]
                    cur_ptxt_info.setPlainText(f'Загруженное количество строк: {r}, колонок: {c}.')
                    if header_row_duplicated > 0:
                        cur_ptxt_info.appendPlainText(f'Обнаружены дубли заголовков: {header_row_duplicated} стр.')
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
            self.update_model_size_info(self._current_model)
            # Активируем стек отмены
            if self._current_model is not None:
                stack = self._current_model.undo_stack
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
                        buf = io.StringIO()
                        writer = csv.writer(buf, delimiter=self.data_config.csv_separator, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
                        writer.writerows(bad_lines)
                        text = buf.getvalue()
                        # Пробуем ИСПРАВИТЬ БИТЫЕ СТРОКИ (удаляем html-сущности)
                        bad_lines_fixed: dict | None = cleaning_html_text(text, self.data_config)
                        # Показываем ДИАЛОГ Редактор битых строк
                        dialog_corrected_bad_lines_view = DialogFixedBadLinesView(parent=self.view)
                        dialog_corrected_bad_lines_contr = DialogFixedBadLinesController(dialog_corrected_bad_lines_view,
                                                                                          parent_width=self.view.width(),
                                                                                          data_config=self.data_config,
                                                                                          bad_lines_list=bad_lines_list,
                                                                                          source_data=bad_lines_fixed,
                                                                                          parent=dialog_corrected_bad_lines_view,
                                                                                         )
                        customize_window_size(self.view, dialog_corrected_bad_lines_view, percent_height=60)
                        dialog_corrected_bad_lines_contr.show_data()
                        result_dialog = dialog_corrected_bad_lines_view.exec()
                        # Если Редактор битых строк закрыт через OK
                        if result_dialog == QDialog.DialogCode.Accepted:
                            df_fixed = dialog_corrected_bad_lines_contr.get_fixed_data()
                            if df_fixed is not None and not df_fixed.empty and cur_table is not None:
                                # Объединяем основной датафрейм с исправленными строками
                                count_rows_fixed = df_fixed.shape[0]
                                # Создаем команду добавления строк
                                cmd = UndoRedoAddRows(
                                                      cur_model,
                                                      df_fixed,
                                                      description=f"Добавление исправленных битых строк (кол-во: {df_fixed.shape[0]})",
                                                      )
                                if stack is not None:
                                    stack.push(cmd)
                                else:
                                    cmd.redo()
                                df = cur_model._data
                                cur_ptxt_info.appendPlainText(f'После исправления битых добавлено строк: {count_rows_fixed}.')

                    # Если любой из диалогов закрыт через Cancel
                    if result_msd == QMessageBox.StandardButton.Cancel or result_dialog == QDialog.DialogCode.Rejected:
                        cur_ptxt_info.appendPlainText('Битые строки проигнорированы.')
                        QMessageBox.warning(self.view, 'Предупреждение', 'Битые строки проигнорированы.\n'
                                                                          'Чтобы вернуться к ним нужно загрузить файл заново.')
            if count_duplicated > 0:
                QMessageBox.information(self.view, 'Сообщение', (f'Обнаружены дубли заголовков: всего {count_duplicated} стр.\n'
                                                                f'Рекомендуется просмотреть (при необходимости, добавить или удалить строки), '
                                                                f'а затем удалить.'))

        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При выводе данных в таблицу произошла ошибка:\n{e}')
        finally:
            self.view.tabData.blockSignals(False)
            self.view.tabInfo.blockSignals(False)

    # endregion

    # region Загрузка данных
    # ======================
    def load_data(self):
        if self.thread_load is not None and self.thread_load.isRunning():
            QMessageBox.warning(self.view, 'Предупреждение', 'Идет загрузка большого файла. Дождитесь окончания процесса.')
            return
        self.view.actModeHandEdit.setChecked(False)
        self.view.cbSelectMode.setCurrentIndex(0)
        # Проверяем что есть данные
        cur_table = get_current_table(self.view.tabData, self._current_idx_tabs)
        if cur_table is not None:
            cur_model = cur_table.model()
        # Пробуем сохранить данные, если в настройках стоит auto_save, в противном случае перезатираем данные (потом сделать отдельную настройку)
        if (cur_table is not None and cur_model is not None
            and cur_model.rowCount() > 0
            and self.app_config.common.auto_save):
            try:
                if not self.auto_save():
                    msd = create_dialog_question(self.view, 'Существующие данные не сохранены. Продолжить загрузку?')
                    if msd.exec() == QMessageBox.StandardButton.Cancel:
                        return
            except Exception as e:
                print({e})

        # Определяем ширину для таблиц
        self.width_table = self.view.width() - self.view.frRight.width() - 20

        extension: str = self.LOAD_FILE_DICT[self.view.cbFileType.currentText()]
        if self.app_config.common.open_last_dir:
            default_dir = self.app_config.common.last_dir
        else:
            default_dir = self.app_config.common.default_load_dir
        if default_dir == '':
            default_dir = self.app_config.common.last_dir
        if not Path(default_dir).is_dir() and not Path(default_dir).is_symlink():
            default_dir = ''
        # Диалог выбора файла
        self.file_path, _ = QFileDialog.getOpenFileName(self.view, f"Открыть {self.view.cbFileType.currentText()}", default_dir, extension)
        if not self.file_path:
            return

        if self.file_path:
            self.app_config.common.last_dir = Path(self.file_path).parent.as_posix()
            self.app_config.save_to_json

        # Определяем расширение файла
        file_ext = get_extension(self.file_path)
        # Проверяем, что расширение файла соответствует разрешенным
        if file_ext not in (".xlsx", ".xls", ".xlsb", ".xlsm", ".csv", ".ods"):
            QMessageBox.warning(self.view, 'Предупреждение', 'Файл не соответствует разрешенным типам данных.')
            return

        big_size = False
        # Определяем размер файла в мегабайтах
        file_size_mb = os.path.getsize(self.file_path) / (1024 * 1024)
        try:
            # СОХРАНЯЕМ СТАРЫЙ КОНФИГ, если он есть
            old_data_config = None
            if self.data_config is not None:
                old_data_config = self.data_config
            self.data_config = None
            engine: str = ''
            # Если расширение файла - это Excel или ODS
            if file_ext in (".xlsx", ".xls", ".xlsb", ".xlsm", ".ods"):
                if file_size_mb > self.app_config.parser.big_excel_size:
                    big_size = True
                # Если в настройках установлена галочка Использовать движки по умолчанию
                if self.app_config.parser.use_engines_default:
                    # Настройки по умолчанию с учетом размера файла
                    engine = "openpyxl"
                    engine = "xlrd" if file_ext == ".xls" and not big_size else "calamine"
                    if file_ext in (".xlsb", ".xlsm"):
                        engine = "calamine"
                    if file_ext == ".xlsx" and big_size:
                        engine = "calamine"
                    if file_ext == ".ods":
                        engine = "calamine" if big_size else "odf"
                    self.app_config.parser.excel_engine = engine
                    if big_size:
                        self.app_config.parser.search_dimension = False
                    else:
                        self.app_config.parser.search_dimension = True
                else:
                    key_engine = file_ext.strip('.')
                    key_engine = f'{key_engine}_engine'
                    engine: str = getattr(self.app_config.parser, key_engine)
                    self.app_config.parser.excel_engine = engine
            else:
                if file_size_mb > 1.5*self.app_config.parser.big_excel_size:
                    big_size = True
                if self.app_config.parser.use_engines_default:
                    engine = 'pyarrow' if big_size else 'python'
                    self.app_config.parser.csv_engine = engine

            big_size_save = self.app_config.save.big_excel_size_save
            if file_ext == '.csv':
                big_size_save = 5*big_size_save
            self.big_size = file_size_mb > big_size_save

            # Меняем курсор на ожидание
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            self.view.statusbar.showMessage('Идет предварительный анализ файла ожидайте', 50000)
            QApplication.processEvents()

            # ПОЛУЧАЕМ self.DATA_CONFIG
            if file_ext in (".xlsx", ".xls", ".xlsb", ".xlsm", ".ods"):
                self.data_config = get_excel_info(self.file_path,
                                                  engine=self.app_config.parser.excel_engine,
                                                  search_dimension=self.app_config.parser.search_dimension)
                self.data_config.dtype = object if self.app_config.parser.dtype else None
            if file_ext == '.csv':
                # из обзора файла CSV
                self.data_config = get_csv_info(self.file_path, parser_config=self.app_config.parser)

            QApplication.restoreOverrideCursor()
            self.view.statusbar.showMessage('')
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
                    result_dialog = dialog_choice_sheets.exec()
                    # Если РЕЗУЛЬТАТ РАБОТЫ ДИАЛОГА ВЫБОРА ЛИСТОВ = OK
                    if result_dialog == QDialog.DialogCode.Accepted:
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

            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            # Загружаем данные для предпросмотра
            dialog_preview_contr.load_data_preview()
            QApplication.restoreOverrideCursor()

            # Подгонка ширины диалогового окна предпросмотра по ширине главного окна
            customize_window_size(self.view, dialog_preview_veiw)
            result_dialog = dialog_preview_veiw.exec()
            # Если РЕЗУЛЬТАТ РАБОТЫ ДИАЛОГА ПРЕДПРОСМОТРА = OK
            if result_dialog == QDialog.DialogCode.Accepted:
                # ПОЛУЧАЕМ ДАННЫЕ ИЗ ФАЙЛА ДЛЯ ГЛАВНОГО ОКНА
                self.data_config = dialog_preview_contr.get_data_config()
                if not big_size:
                    QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
                    all_data: dict = get_data(self.data_config,
                                              self.app_config.parser.count_rows,
                                              set_header=True)
                    self.output_data_tab_widget(all_data)
                else:
                    # Если файл большой
                    speed = self.ENGINE_SPEED_MB_PER_SEC.get(engine, 10.0)
                    estimated_seconds = int(max(0.4, file_size_mb / speed)*10)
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

    # Загрузить текущую таблицу из памяти
    # ===================================
    def load_current_df(self, idx: int):
        cur_table = get_current_table(self.view.tabData, idx)
        if cur_table is None:
            return
        cur_model = cast(DataToPandas, cur_table.model())
        sheet_name = self.view.tabData.tabText(idx)
        df: pd.DataFrame | None = self.df_dict.get(sheet_name)
        if df is not None:
            # Очищаем модель, включая undo-стек
            cur_model.clear_data()
            df_copy = df.copy()
            cur_model.update_data(df_copy)
            self.update_model_size_info(cur_model)
            cur_ptxt = get_current_ptxt(self.view.tabInfo, idx)
            if cur_ptxt is not None:
                cur_ptxt.appendPlainText('Загружена ранее сохраненная копия таблицы.')

    # Загрузить таблицы из памяти
    # ===========================
    def load_df(self):
        try:
            if not self.view.chbApplyAll.isChecked():
                self.load_current_df(self._current_idx_tabs)
            else:
                msd = create_dialog_question(self.view, 'Будут обновлены таблицы на всех вкладках. Продолжить?')
                if msd.exec() == QMessageBox.StandardButton.Cancel:
                    return
                for i in range(self.view.tabData.count()):
                    self.load_current_df(i)
        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При загрузке таблиц из памяти произошла ошибка: {e}')

    # endregion

    # region Сохранение
    # =================

    # Автосохранение в файл
    # =====================
    def auto_save(self) -> bool:
        result = False
        file_name_save = None
        if self.app_config.common.auto_save:
            if self.app_config.common.open_last_dir:
                default_dir = self.app_config.common.last_dir
            else:
                default_dir = self.app_config.common.default_save_dir
            if default_dir != '' and Path(default_dir).is_dir():
                file_name_save = self.data_config.file_name if self.data_config is not None and self.data_config.file_name else None
            if file_name_save:
                file_path_save = rf'{default_dir}/{file_name_save}'
                file_path_save = normalize_excel_path(file_path_save)
                result = self.save_to_file(get_unique_path(file_path_save))
        if not file_name_save:
            msb = create_dialog_question(self.view, ('При выгрузке данных в таблицу, все текущие данные будут потеряны.\n'
                                                     'Запустить процесс сохранения?'))
            if msb.exec() == QMessageBox.StandardButton.Ok:
                result =self.save_to_file()
        return result

    # Сохранение в файл
    # =================
    def save_to_file(self, file_path_save: str | None = None) -> bool:
        # Проверяем что вообще есть данные
        cur_table = get_current_table(self.view.tabData, self._current_idx_tabs)
        if cur_table is None:
            return False

        if self.big_size and self.thread_save is not None and self.thread_save.isRunning():
            QMessageBox.information(self.view, 'Сообщение', 'Текущий процесс сохранения не завершен. Новое сохранение не возможно.')
            return False

        if not file_path_save:
            file_filter = ";;".join(f"{name} {ext}" for name, ext in self.SAVE_FILE_DICT.items())

            if self.app_config.common.open_last_dir:
                default_dir = self.app_config.common.last_dir
            else:
                default_dir = self.app_config.common.default_save_dir
            if not Path(default_dir).is_dir() and not Path(default_dir).is_symlink():
                default_dir = ''

            # Вызываем диалог сохранения
            path_save, selected_filter = QFileDialog.getSaveFileName(self.view,"Сохранить файл", default_dir,
                                                                    file_filter)
            if not path_save:
                return False
            if selected_filter.startswith('Excel'):
                ext_save = '.xlsx'
            if selected_filter.startswith('CSV'):
                ext_save = '.csv'
            if selected_filter.startswith('ODS'):
                ext_save = '.ods'
            path_save = normalize_save_path(path_save, ext_save)
        else:
            path_save = file_path_save

        if path_save:
            self.app_config.common.last_dir = Path(path_save).parent.as_posix()
            self.app_config.save_to_json

        file_ext = get_extension(path_save)

        sheets_dict: dict[str, pd.DataFrame] = {}
        CHUNK_SIZE = 1048500
        if file_ext in ('.xlsx', '.ods'):
            for i in range(self.view.tabData.count()):
                sheet_name = self.view.tabData.tabText(i)
                cur_table = cast(QTableView, self.view.tabData.widget(i))
                if cur_table is not None and cur_table.model() is not None:
                    cur_model = cast(DataToPandas, cur_table.model())
                    if cur_model.rowCount() == 0:
                        continue
                    if cur_model.rowCount() < CHUNK_SIZE:
                        sheets_dict[sheet_name] = get_order_cols_view(cur_table, cur_model._data)
                    else:
                        # Если в таблице строк больше CHUNK_SIZE
                        for part_num, start_row in enumerate(range(0, cur_model.rowCount(), CHUNK_SIZE), start=1):
                            chunk_df = cur_model._data.iloc[start_row : start_row + CHUNK_SIZE]
                            # Имя листа в Excel не должно быть длиннее 31 символа
                            cur_sheet_name = f"{sheet_name[:22]}_part{part_num}"
                            sheets_dict[cur_sheet_name] = get_order_cols_view(cur_table, chunk_df)
        if file_ext == '.csv':
            sheet_name = 'csv'
            df = None
            for i in range(self.view.tabData.count()):
                cur_table = cast(QTableView, self.view.tabData.widget(i))
                cur_model = cast(DataToPandas, cur_table.model())
                if cur_model.rowCount() == 0:
                    continue
                current_df = cur_model._data
                df = pd.concat([df, current_df], ignore_index = True)
            if df is not None:
                sheets_dict[sheet_name] = get_order_cols_view(cur_table, df)
        if not sheets_dict:
            QMessageBox.critical(self.view, 'Ошибка', 'Не удалось сформировать данные для сохранения.')
            return False

        # Готовим save_config
        save_config: SaveConfig = self.app_config.save
        save_config.file_path = path_save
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
                # Меняем курсор на ожидание
                QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
                result_save = save_data(sheets_dict, save_config,)
                self.save_finished(result_save)
            else:
                # Если файл большой
                speed = speed = self.ENGINE_SPEED_MB_PER_SEC.get(engine, 20.0)
                estimated_seconds = int(max(0.4, file_size_mb / speed))
                if file_ext != '.csv':
                    estimated_seconds = estimated_seconds*5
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
            QApplication.restoreOverrideCursor()
        return True

    # Завершаем сохранение
    # ====================
    def save_finished(self, result):
        result_save: bool = result['result_save']
        file_path: str = result['file_path']
        error: Exception = result['error']
        file_name = os.path.basename(file_path)
        msg = f"Файл {file_name} успешно сохранен. Стек отмен очищен." if result_save else f"Не удалось сохранить файл {file_name}."
        self.view.statusBar().showMessage(msg, 10000)
        if not result_save and error is not None:
            msg = format_read_error(error, file_path, '')
            QMessageBox.critical(self.view, 'Ошибка', msg)

    # Сохранить текущую таблицу в память
    # ==================================
    def save_current_df(self, idx: int):
        cur_table = get_current_table(self.view.tabData, idx)
        if cur_table is None:
            return
        cur_model = cast(DataToPandas, cur_table.model())
        if cur_model is None or cur_model.rowCount() == 0:
            return
        df = cur_model._data
        sheet_name = self.view.tabData.tabText(idx)
        self.df_dict[sheet_name] = df.copy()

    # Сохранить таблицы в память
    # ==========================
    def save_df(self):
        if not self.view.chbApplyAll.isChecked():
            self.save_current_df(self._current_idx_tabs)
        else:
            for i in range(self.view.tabData.count()):
                self.save_current_df(i)

    # endregion

    # region Редактирование

    # Показать диалог Редактировать строку
    # ====================================
    def show_edit_row(self, sep: str | None = None, bad_lines: list [list] | None = None, mode: str = 'edit_row') -> dict | None:
        if not self.view.tabData.findChild(QTableView):
            return None
        try:
            cur_table = get_current_table(self.view.tabData, self._current_idx_tabs)
            if cur_table is None:
                return None
            model = cur_table.model()
            if model is None:
                return None

            if mode == 'edit_row':
                cur_table.setFocus()
                current_index = cur_table.currentIndex()
                stack = self.undo_group.activeStack()
                if not current_index.isValid():
                    QMessageBox.warning(self.view, 'Предупреждение', 'Выделите строку для редактирования.')
                    return
            else:
                current_index = None
                stack = None

            # Передаем стандартный QModelIndex в контроллер
            dialog_edit_row = DialogEditRow(parent=self.view)
            if mode == 'bad_lines':
                dialog_edit_row.setWindowTitle('Редактирование битых строк')
            dialog_edit_row_contr = DialogEditRowController(dialog_edit_row,
                                                            row_index=current_index,
                                                            header=cur_table.horizontalHeader(),
                                                            parent = dialog_edit_row,
                                                            sep = sep,
                                                            bad_lines = bad_lines,
                                                            mode = mode,
                                                            undo_stack=stack
                                                            )
            dialog_edit_row_contr.fill_data_row()

            percent_height = calc_height_dialog(self.view, model.columnCount(), fix_height=300)
            customize_window_size(self.view, dialog_edit_row, percent_width=95, percent_height=percent_height)

            if dialog_edit_row.exec() == QDialog.DialogCode.Accepted:
                if mode == 'bad_lines':
                    return dialog_edit_row_contr.get_fixed_data()
            else:
                return None
        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При редактировании строки произошла ошибка:\n{e}')

    # Режим ручного редактирования
    # ============================
    def mode_hand_edit(self, checked: bool):
        # Проверяем что вообще есть данные
        cur_table = get_current_table(self.view.tabData, self._current_idx_tabs)
        if cur_table is None:
            self.view.actModeHandEdit.setChecked(False)
            QMessageBox.information(self.view, 'Сообщение', 'Режим ручного редактирования не включен, т.к. нет данных.')
            return
        if checked:
            # Включаем редактирование по двойному клику, клавише F2
            triggers = (
                QAbstractItemView.EditTrigger.DoubleClicked
                | QAbstractItemView.EditTrigger.EditKeyPressed
                #| QAbstractItemView.EditTrigger.AnyKeyPressed    # сделать опционально
            )
            self.view.cbSelectMode.setCurrentIndex(3)
        else:
            triggers = QAbstractItemView.EditTrigger.NoEditTriggers
        for table in self.view.tabData.findChildren(QTableView):
                table.setEditTriggers(triggers)
        for widget in self.HAND_EDIT_WIDGETS:
            widget.setEnabled(checked)
        cur_table.setFocus()

    # Вставить строку выше текущей
    # ============================
    def insert_row_above(self):
        if not self.view.tabData.findChild(QTableView):
            return
        try:
            cur_table = cast(QTableView, self.view.tabData.widget(self._current_idx_tabs))
            cur_model = cast(DataToPandas, cur_table.model())
            if cur_model is None:
                return
            current_index = cur_table.currentIndex()
            if not current_index.isValid():
                QMessageBox.warning(self.view, 'Предупреждение', 'Укажите строку выше которой необходимо добавить новую строку.')
                return
            row_idx = current_index.row()
            dialog_insert_row = DialogInsertRow(parent=self.view)
            dialog_insert_row_contr = DialogInsertRowController(
                                                    dialog_view=dialog_insert_row,
                                                    header=cur_table.horizontalHeader(),
                                                    may_be_empty=False,
                                                    unique=False,
                                                    parent = self.view,
                                                    )
            if dialog_insert_row.exec() == QDialog.DialogCode.Accepted:
                row_data = list(dialog_insert_row_contr.data_dict.values())
                # Создаем команду добавления строки
                cmd = UndoRedoInsertRowAbove(
                                        cur_model,
                                        row_idx,
                                        row_data,
                                        description=f"Вставка строки на позицию ({row_idx})",
                                        )
                self.undo_stack_push(cur_model, cmd)
        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При добавлении строки выше текущей произошла ошибка:\n{e}')

    # Вставить строку в конец
    # =======================
    def insert_row_end(self):
        if not self.view.tabData.findChild(QTableView):
            return
        try:
            cur_table = cast(QTableView, self.view.tabData.widget(self._current_idx_tabs))
            cur_model = cast(DataToPandas, cur_table.model())
            if cur_model is None:
                return
            dialog_insert_row = DialogInsertRow(parent=self.view)
            dialog_insert_row_contr = DialogInsertRowController(
                                                    dialog_view=dialog_insert_row,
                                                    header=cur_table.horizontalHeader(),
                                                    may_be_empty=False,
                                                    unique=False,
                                                    parent = self.view,
                                                    )
            if dialog_insert_row.exec() == QDialog.DialogCode.Accepted:
                row_data = list(dialog_insert_row_contr.data_dict.values())
                row_df = pd.DataFrame([row_data])
                row = {cur_model.rowCount()}
                # Создаем команду добавления строки
                cmd = UndoRedoAddRows(
                                      cur_model,
                                      row_df,
                                      description=f"Добавление строки на позицию ({row})",
                                      )
                self.undo_stack_push(cur_model, cmd)
        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При добавлении строки в конец таблицы произошла ошибка:\n{e}')

    # Удаление строк из текущей таблицы
    # =================================
    def delete_rows_from_current_table(self, table: QTableView):
        model = cast(DataToPandas, table.model())
        if model is None:
            return
        selection_model = table.selectionModel()
        if selection_model is None or not selection_model.hasSelection():
            return
        rows_idx_list: list[int] = get_selected_rows(table)
        if not rows_idx_list:
            return
        cmd = UndoRedoDeleteRows(
                                 model=model,
                                 rows_idx_list=rows_idx_list,
                                 description=f'Удаление строк (кол-во: {len(rows_idx_list)})',
                                )
        self.undo_stack_push(model, cmd)

    # Удаление столбцов из текущей таблицы
    # ====================================
    def delete_cols_from_current_table(self, table: QTableView):
        model = cast(DataToPandas, table.model())
        if model is None:
            return
        # Если выделение прошло кликом по заголовку
        if model.fl_selected_cols:
            cols_idx_list = list(model.selected_cols)
            model.clear_selection_cols()
        else:
            selection_model = table.selectionModel()
            if selection_model is None or not selection_model.hasSelection():
                return
            cols_idx_list: list[int] = get_selected_cols(table)
        if not cols_idx_list:
            return
        cmd = UndoRedoDeleteColumns(
                                 model=model,
                                 cols_idx_list=cols_idx_list,
                                 description=f'Удаление столбцов (кол-во: {len(cols_idx_list)})',
                                )
        self.undo_stack_push(model, cmd)
        #set_equal_interactive_columns(table, model.columnCount(), self.width_table)

    # Удаление ячеек из текущей таблицы
    # =================================
    def delete_cells_from_current_table(self, table: QTableView):
        model = cast(DataToPandas, table.model())
        if model is None:
            return
        selection_model = table.selectionModel()
        if selection_model is None or not selection_model.hasSelection():
            return
        # Если выделены строки или колонки целиком (возможно для режимов ExtendedSelection и MultiSelection)
        rows_idx: set[int] = {idx.row() for idx in selection_model.selectedRows()}
        if rows_idx:
            self.delete_rows_from_current_table(table)
            return
        cols_idx: set[int] = {idx.column() for idx in selection_model.selectedColumns()}
        if cols_idx:
            self.delete_cols_from_current_table(table)
            return
        cells_idx: set[tuple[int, int, Any]] = {
                                                (idx.row(), idx.column(), model._data.iat[idx.row(), idx.column()])
                                                for idx in selection_model.selectedIndexes()
                                                }
        cmd = UndoRedoUpdateCellsScalar(
                                        model=model,
                                        cells_idx_list=sorted(cells_idx),
                                        new_val=pd.NA,
                                        description=f'Удаление ячеек (кол-во: {len(cells_idx)})'
                                        )
        self.undo_stack_push(model, cmd)

    # Удалить выделенное
    # ==================
    def delete_selected(self):
        if self._current_table is None or self._current_model is None:
            QMessageBox.information(self.view, 'Сообщение', 'Таблица не создана, удаление не возможно.')
            return
        idx_selection = self.view.cbSelectMode.currentIndex()
        if not self.view.chbApplyAll.isChecked():
            if idx_selection == 0:
                self.delete_rows_from_current_table(self._current_table)
            elif idx_selection == 1:
                self.delete_cols_from_current_table(self._current_table)
            elif idx_selection == 2:
                self.delete_cells_from_current_table(self._current_table)
        else:
            for i in range(self.view.tabData.count()):
                table = get_current_table(self.view.tabData, i)
                if table is None:
                    continue
                if idx_selection == 0:
                    self.delete_rows_from_current_table(table)
                elif idx_selection == 1:
                    self.delete_cols_from_current_table(table)
                elif idx_selection == 2:
                    self.delete_cells_from_current_table(table)
        self.update_model_size_info(self._current_model)

    # endregion

    # region Прочее
    # =============

    # Чекбоксы Загружать все листы
    # ============================
    def on_cb_file_type_changed(self, text: str):
        if text in ('Excel', 'ODS'):
            self.view.chbLoadAllSheets.setEnabled(True)
        else:
            self.view.chbLoadAllSheets.setEnabled(False)

    # Показать диалог Настройки
    # =========================
    def show_setting(self):
        dialog_settings = DialogSettings(parent=self.view)
        dialog_settings_contr = DialogSettingsController(dialog_settings, self.app_config, dialog_settings)
        if dialog_settings.exec() == QDialog.DialogCode.Accepted:
            self.app_config = dialog_settings_contr.get_app_config()

    # Выбор режима выделения
    # ======================
    def on_cb_select_mode_changed(self, index: int):
        for i in range(self.view.tabData.count()):
            cur_table = get_current_table(self.view.tabData, i)
            if cur_table is None:
                continue
            cur_model = cast(DataToPandas, cur_table.model())
            if cur_model is None:
                continue
            behavior = cur_table.selectionBehavior()
            mode = cur_table.selectionMode()
            header = cur_table.horizontalHeader()
            if index == 0:  # строки
                if behavior == QTableView.SelectionBehavior.SelectRows and mode == QTableView.SelectionMode.MultiSelection:
                 return
            elif index == 1:  # колонки
                if cur_model.fl_selected_cols:
                    return
            elif index == 2:  # ячейки
                if behavior == QTableView.SelectionBehavior.SelectItems and mode == QTableView.SelectionMode.ExtendedSelection:
                    return
            else:  # ничего
                if mode == QTableView.SelectionMode.NoSelection and not cur_model.fl_selected_cols:
                    return

            cur_model.fl_selected_cols = False
            cur_table.selectionModel().clear()
            cur_model.clear_selection_cols()
            header.setSectionsClickable(False)

            if index == 0:  # строки
                cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
                cur_table.setSelectionMode(QTableView.SelectionMode.MultiSelection)
            elif index == 1:  # колонки
                header.setSectionsClickable(True)
                cur_table.setSelectionMode(QTableView.SelectionMode.NoSelection)
                cur_model.fl_selected_cols = True
            elif index == 2:  # ячейки
                cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectItems)
                cur_table.setSelectionMode(QTableView.SelectionMode.ExtendedSelection)
            else:  # ничего
                cur_table.setSelectionMode(QTableView.SelectionMode.NoSelection)

    # Снять выделение
    # ===============
    def unselect(self):
        if not self.view.chbApplyAll.isChecked():
            if self._current_table is not None:
                self._current_table.clearSelection()
            if self._current_model is not None:
                self._current_model.clear_selection_cols()
        else:
            for i in range(self.view.tabData.count()):
                cur_table = get_current_table(self.view.tabData, i)
                if cur_table is None:
                    continue
                cur_table.clearSelection()
                cur_model = cast(DataToPandas, cur_table.model())
                if cur_model is None:
                    continue
                cur_model.clear_selection_cols()

    # Выполнение команды через undo-redo
    # ==================================
    def undo_stack_push(self, model: DataToPandas, cmd: QUndoCommand):
        stack = model.undo_stack
        if stack is not None:
            stack.push(cmd)
        else:
            cmd.redo()

    # endregion

    # region Трансформация
    # ====================

    # reset_index не применять!

    # Выбор действия
    # ==============
    def on_cb_choose_transform_changed(self, text: str):
        if self._current_table is None or self._current_model is None:
            self.view.cbChooseTransform.setCurrentIndex(0)
        if text in self.transform_dict:
            instruction = self.transform_dict[text][1]
            self.view.ptxtTransformInstruction.setPlainText(str(instruction))

        self.view.create_transform_widgets(text)

    # Кнопка Выполнить трансформацию
    # ==============================
    def on_apply_transform_clicked(self):
        name = self.view.cbChooseTransform.currentText()
        if name in self.transform_dict:
            func = self.transform_dict[name][0]
            func()

    # Ничего не выбрано
    # =================
    def transform_empty(self):
        pass

    # Выделить категории
    # ==================
    def transform_categories(self):
        if self._current_table is None or self._current_model is None:
            return
        cols = self._current_model.selected_cols
        if len(cols) != 1:
            QMessageBox.warning(self.view, 'Предупреждение', 'Выделите одну колонку.')
            return
        df = self._current_model._data.copy()
        if 'Категория' in df.columns:
            QMessageBox.warning(self.view, 'Предупреждение', 'Колонка «Категория» уже существует.')
            return
        # Номер колонки из множества
        (col,) = cols
        col_name = df.columns[col]
        cmd = UndoRedoInsertColumnCategory(
                                            model=self._current_model,
                                            col_idx=col,
                                            col_name=col_name,
                                           )
        self.undo_stack_push(self._current_model, cmd)
        self.unselect()
        if self._current_model._data['Категория'].isna().all():
            QMessageBox.information(self.view, 'Информация', 'В указанной колонке нет строк, '
                                                              'соответствующих критерию «Категория».\n'
                                                              'Создана пустая колонка «Категория».')

    # Заполнить пустоты
    # =================
    def transform_ffill_emptys(self):
        if self._current_table is None or self._current_model is None:
            return
        df = self._current_model._data.copy()
        if self.view.chb_ffill_all.isChecked():
            selected_cols = df.columns.tolist()
        else:
            selected_cols: list[str] =  [col_name for idx, col_name in enumerate(df.columns) if idx in self._current_model.selected_cols]
        if not selected_cols:
            QMessageBox.warning(self.view, 'Предупреждение', 'Выделите хотя бы одну колонку.')
            return

        cmd = UndoRedoFfill(self._current_model, selected_cols)
        self.undo_stack_push(self._current_model, cmd)
        self.unselect()

    # endregion
