import gc
from typing import cast

import pandas as pd
import numpy as np
from PySide6.QtGui import QPalette, QUndoStack, QBrush
from PySide6.QtCore import QAbstractProxyModel, QItemSelection, QItemSelectionModel
from PySide6.QtWidgets import (QTableView, QHeaderView, QWidget, QDialog, QTabWidget, QLayout, QApplication,
                               QPushButton, QComboBox, QCheckBox, QAbstractSpinBox, QLineEdit, QMessageBox,
                               QAbstractItemView, QPlainTextEdit
                               )

from data_to_pandas import DataToPandas


# Выравнивание колонок для таблиц с листами Excel в tabData
# =========================================================
def set_equal_interactive_columns(table: QTableView, col_count: int, width: int):
    header = table.horizontalHeader()
    # Убираем авто-растяжение последней колонки
    header.setStretchLastSection(False)
    # Считаем ширину колонки из ширины главного окна (self.estimated_width)
    w = (width - 120)//col_count
    if w < 85:
        w = 85
    # Устанавливаем дефолтный размер для колонок
    header.setDefaultSectionSize(w)
    # Включаем интерактивный режим для мыши
    header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)


# Подгонка размеров диалогового окна по размерам главного окна
# ============================================================
def customize_window_size(parent: QWidget, dialog_view: QDialog, percent_width: int | None = None, percent_height: int | None = None):
    # если проценты None, то диалоговое окно почти поразмерам родительского
    main_size = parent.geometry()
    if percent_width is not None:
        w = int(main_size.width()*percent_width/100)
        x = main_size.x() + (main_size.width() - w) // 2
    else:
        w = main_size.width() - 20
        x = main_size.x() + 10
    if percent_height is not None:
        h = int(main_size.height()*percent_height/100)
        y = main_size.y() + (main_size.height() - h) // 2
    else:
        h = main_size.height() - 50
        y = main_size.y() + 10
    dialog_view.setGeometry(x, y, w, h)


# Применение маски для выделения строк в таблице
# ==============================================
def apply_mask_to_table(table: QTableView, mask: pd.Series) -> int:
    """Вариант через объединение непрерывно идущих выделенных строк в диапазоны (через np.diff)."""
    selection_model = table.selectionModel()
    selection_model.clearSelection()
    if mask.empty:
        return 0
    model = cast(DataToPandas, table.model())
    last_col = model.columnCount() - 1
    if last_col < 0:
        return 0

    mask_arr = mask.to_numpy(dtype=bool)
    # Если в маске нет True
    if not(mask_arr.any()):
        return 0

    # Добавляем False по краям, чтобы поймать границы на 0-й и последней строках
    added = np.r_[False, mask_arr, False]
    # Устанавливаем границы блоков выделения (где False изменяется на True и наоборот),
    # для этого переводим bool в 0 и 1 и считаем разницу. 1-старт блока, -1-конец блока
    borders = np.diff(added.astype(np.int8))
    # Выбираем начало и конец диапазонов выделения
    starts = np.flatnonzero(borders == 1).tolist()
    ends = (np.flatnonzero(borders == -1)  - 1 ).tolist()  # -1, так как end включительно

    # Формируем объекты QItemSelection по диапазонам
    selection = QItemSelection()
    for start_row, end_row in zip(starts, ends):
        top_left = model.index(start_row, 0)
        bottom_right = model.index(end_row, last_col)
        selection.select(top_left, bottom_right)
    # Выделяем строки
    selection_model.select(selection, QItemSelectionModel.SelectionFlag.Select)
    return len(selection_model.selectedRows())


# Получаем маску из выделенных строк
# ==================================
def get_mask_from_table(table: QTableView) -> pd.Series:
    """Может понадобиться если нужно объединить выделение из таблицы с другим фильтром pandas через побитовые операции."""
    model = cast(DataToPandas, table.model())
    if model is None:
        return pd.Series(dtype=bool)

    row_count =model.rowCount()
    # Создаем массив из 0 (быстрее чем pd.Seies)
    mask_arr = np.zeros(row_count, dtype=bool)

    selection_model = table.selectionModel()
    if selection_model is not None:
        # selection() возвращает список прямоугольных диапазонов (QItemSelectionRange)
        selection = selection_model.selection()
        for i in range(selection.count()):
            sel_range = selection.at(i)
            # Заполняем срез маски от верхней до нижней границы диапазона за одну операцию
            mask_arr[sel_range.top() : sel_range.bottom() + 1] = True

    return pd.Series(mask_arr, dtype=bool)

# Установка модели в QTableView
# =============================
def set_model_to_table(df: pd.DataFrame,
                       width_table: int,
                       undo_stack: QUndoStack | None = None,
                       mask: pd.Series | None = None,
                       select_row: bool = False,
                       ) -> QTableView | None:
    cur_model = DataToPandas(df, undo_stack=undo_stack, mask=mask)
    cur_table = QTableView()
    cur_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

    # Привязываем сигнал клика по заголовкам колонок (чтобы не тормозило выделение колонок больших файлов)
    cur_table.horizontalHeader().sectionClicked.connect(cur_model.toggle_column_selection)

    # Настраиваем выделение строк в модели
    if select_row:
        cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        cur_table.setSelectionMode(QTableView.SelectionMode.MultiSelection)
    else:
        cur_table.setSelectionMode(QTableView.SelectionMode.NoSelection)

    # Устанавливаем стиль в таблице, чтобы выделенные ячейки всегда оставались желтыми
    palette = cur_table.palette()
    # Берем текущий цвет выделения и текста из активного состояния
    active_highlight = palette.color(QPalette.ColorGroup.Active, QPalette.ColorRole.Highlight)
    active_text = palette.color(QPalette.ColorGroup.Active, QPalette.ColorRole.HighlightedText)
    cur_model._highlight_brush = QBrush(active_highlight)
    # Назначаем их же для неактивного состояния (когда фокус ушел с таблицы)
    palette.setColor(QPalette.ColorGroup.Inactive, QPalette.ColorRole.Highlight, active_highlight)
    palette.setColor(QPalette.ColorGroup.Inactive, QPalette.ColorRole.HighlightedText, active_text)
    cur_table.setPalette(palette)

    cur_table.setModel(cur_model)
    # Настройка отображения колонок (равные столбцы)
    set_equal_interactive_columns(cur_table, df.shape[1], width_table)
    cur_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")
    return cur_table


# Получить таблицу с вкладки
# ==========================
def get_current_table(tab_widget: QTabWidget, idx: int) -> QTableView | None:
    if not tab_widget.findChild(QTableView):
        return None
    tab = tab_widget.widget(idx)
    if tab is None:
        return None
    if isinstance(tab, QTableView):
        return tab
    return tab.findChild(QTableView)

# Получить QPlainTextEdit с вкладки
# =================================
def get_current_ptxt(tab_widget: QTabWidget, idx: int) -> QPlainTextEdit | None:
    if not tab_widget.findChild(QPlainTextEdit):
        return None
    tab = tab_widget.widget(idx)
    if tab is None:
        return None
    if isinstance(tab, QPlainTextEdit):
        return tab
    return tab.findChild(QPlainTextEdit)


# Очистка данных в QTableView (после больших файлов)
# ==================================================
def clear_table(table: QTableView | None) -> None:
    #Безопасно отвязывает модель (включая прокси-модели), очищает DataFrame и освобождает память.
    if table is None:
        return

    sel_model = table.selectionModel()
    model = cast(DataToPandas, table.model())
    if model is not None and model.undo_stack is not None:
        model.undo_stack.clear()
    table.setModel(None)

    if sel_model is not None:
        sel_model.deleteLater()

    # Разматываем цепочку прокси-моделей (если в будущем появятся сортировка или фильтры)
    while isinstance(model, QAbstractProxyModel):
        proxy = model
        model = proxy.sourceModel()
        proxy.setSourceModel(None) # type: ignore[arg-type]
        if proxy.parent() is None:
            proxy.deleteLater()
    # Очищаем саму исходную модель DataToPandas
    if model is not None:
        if isinstance(model, DataToPandas):
            model.clear_data()
        if hasattr(model, "deleteLater") and model.parent() is None:
            model.deleteLater()


def clear_tabwidget(tab_widget: QTabWidget):
    if tab_widget.count() == 0:
        return
    # Идем с конца к началу, чтобы индексы не плыли при удалении
    for i in range(tab_widget.count() - 1, -1, -1):
        tab = tab_widget.widget(i)
        if tab is None:
            continue
        for table in tab.findChildren(QTableView):
            clear_table(table)
        # Удаляем саму вкладку
        tab_widget.removeTab(i)
        tab.deleteLater()
    # Просим Qt обработать все deleteLater() прямо сейчас
    QApplication.processEvents()
    # Вызываем сборщик мусора
    gc.collect()


# Массово включает или выключает все элементы управления на форме
# ===============================================================
def set_enabled_controls(parent: QWidget, enabled: bool):
    # Перечисляем основные типы интерактивных виджетов
    control_types = (QPushButton, QComboBox, QCheckBox, QAbstractSpinBox, QLineEdit)
    # Ищем их по всему главному окну self.view
    for widget_type in control_types:
        for widget in parent.findChildren(widget_type):
            widget.setEnabled(enabled)


# Получаем список выделенных строк QTableView
# ===========================================
def get_selected_rows(cur_table:  QTableView) -> list:
    # специальный контейнер QModelIndexList
    # (типа списка объектов QModelIndex)
    selected_indexes = cur_table.selectionModel().selectedRows()
    if not selected_indexes:
        return []
    return sorted({idx.row() for idx in selected_indexes})


# Получаем список выделенных колонок QTableView
# =============================================
def get_selected_cols(cur_table:  QTableView) -> list:
    selected_indexes = cur_table.selectionModel().selectedColumns()
    if not selected_indexes:
        return []
    return sorted({idx.column() for idx in selected_indexes})


# Создаем стандартный диалог подтверждение OK | Cancel
# ====================================================
def create_dialog_question(parent: QWidget, text: str) -> QMessageBox:
    msg_box = QMessageBox(parent)
    msg_box.setWindowTitle("Подтверждение")
    msg_box.setText(text)
    msg_box.setIcon(QMessageBox.Icon.Question)
    # Добавляем стандартные кнопки
    msg_box.setStandardButtons( QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel )
    # Находим стандартную кнопку Cancel и меняем ей текст
    cancel_button = msg_box.button(QMessageBox.StandardButton.Cancel)
    cancel_button.setText("Отмена")
    return msg_box


# Очистка QLayout
# ===============
def clear_layout(layout: QLayout | None) -> None:
    """Полностью удаляет все виджеты, спейсеры и вложенные компоновщики из любого QLayout."""
    if layout is None:
        return
    while layout.count():
        item = layout.takeAt(0)
        if item is None:
            continue
        # Если внутри лежит обычный виджет (QLabel, QLineEdit, QPushButton и т.д.)
        widget = item.widget()
        if widget is not None:
            widget.setParent(None)
            widget.deleteLater()
        # Если внутри лежит вложенный QLayout (например, QHBoxLayout внутри QVBoxLayout)
        child_layout = item.layout()
        if child_layout is not None:
            clear_layout(child_layout)
            child_layout.deleteLater()


# Определяем для диалога процент по высоте
# ========================================
def calc_height_dialog(parent: QWidget, count_col: int, fix_height: int = 100) -> int:
    height_win = parent.geometry().height()
    estimated_height = 50*count_col + fix_height
    percent_height = int((estimated_height/height_win)*100)
    return min(percent_height, 95)
