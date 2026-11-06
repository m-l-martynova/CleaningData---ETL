from PySide6.QtWidgets import QTableView, QHeaderView, QWidget, QDialog, QTableView
from cleaning_data import DataToPandas
import pandas as pd

#############################################################
# Выравнивание колонок для таблиц с листами Excel в tabData #
#############################################################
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

#########################################
# Подгонка ширины диалогового окна      #
# по ширине главного окна #             #
#########################################
def customize_window_size(parent: QWidget, dialog_view: QDialog, percent_width: int | None = None, percent_height: int | None = None):
    # если проценты None, то диалоговое окно почти поразмерам родительского
    main_size = parent.geometry()
    if percent_width is not None:
        pass
    else:
        w = main_size.width()-20
        x = main_size.x()
    if percent_height is not None:
        pass
    else:
        h = main_size.height()-20
        y = main_size.y()
    dialog_view.setGeometry(x, y, w, h)


def set_model_to_table(df: pd.DataFrame, width_table: int) -> QTableView | None:
    cur_model = DataToPandas(df)
    cur_table = QTableView()
    cur_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
    cur_table.setModel(cur_model)
    cur_model.update_data(df)
    # Настройка отображения колонок (равные столбцы)
    set_equal_interactive_columns(cur_table, df.shape[1], width_table)
    cur_table.setStyleSheet("QHeaderView::section { font-weight: bold; }")
    return cur_table
