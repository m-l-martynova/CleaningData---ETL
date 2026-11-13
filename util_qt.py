from PySide6.QtWidgets import (QTableView, QHeaderView, QWidget, QDialog, QTabWidget, QApplication, 
                               QPushButton, QComboBox, QCheckBox, QAbstractSpinBox, QLineEdit,
                               QPlainTextEdit)
from data_to_pandas import DataToPandas
import pandas as pd
import gc
from util_data import clear_df, get_info_sheet_text, DataConfig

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

################################
# Передача данных в QTableView #
################################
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

###############################
# Очистка данных в QTableView #
# (после больших файлов)      #
###############################
def _clear_tabwidget (tab_widget: QTabWidget):
    if tab_widget.count() == 0:
        return
    for i in range(tab_widget.count()):
        tab = tab_widget.widget(i)
        if tab is None:
            continue
        for table in tab.findChildren(QTableView):
            model = table.model()
            table.setModel(None)
            if model is not None:
                if isinstance(model, DataToPandas):
                    model.clear_data()
                if model.parent() is None:
                    model.deleteLater()
        tab.setParent(None)
        tab.deleteLater()

    tab_widget.clear()
    # Выполняем удаление данных из модели незамедлительно 
    # (возможно это избыточно, надо посмотреть)
    QApplication.processEvents()
    # Принудительно вызываем сборщик мусора
    # (возможно это избыточно, надо посмотреть)
    gc.collect()

def clear_tabwidget(tab_widget: QTabWidget):
    if tab_widget.count() == 0:
        return
    # Идем с конца к началу, чтобы индексы не плыли при удалении
    for i in range(tab_widget.count() - 1, -1, -1):
        tab = tab_widget.widget(i)
        if tab is None:
            continue
        for table in tab.findChildren(QTableView):
            model = table.model()
            table.setModel(None)  # Отвязываем модель от отображения
            if model is not None:
                # Очищаем тяжелый DataFrame внутри модели
                if isinstance(model, DataToPandas):
                    model.clear_data()
                # Проверяем, что это именно объект Qt (имеет метод deleteLater)
                if hasattr(model, 'deleteLater'):
                    if model.parent() is None:
                        model.deleteLater()
        # Удаляем саму вкладку
        tab_widget.removeTab(i) 
        tab.deleteLater()       
    # Просим Qt обработать все deleteLater() прямо сейчас
    QApplication.processEvents()
    # Вызываем сборщик мусора
    gc.collect()


####################################
# Массово включает или выключает   #
# все элементы управления на форме #
####################################
def set_enabled_controls(parent: QWidget, enabled: bool):
    # Перечисляем основные типы интерактивных виджетов
    control_types = (QPushButton, QComboBox, QCheckBox, QAbstractSpinBox, QLineEdit)
    
    # Ищем их по всему главному окну self.view
    for widget_type in control_types:
        for widget in parent.findChildren(widget_type):
            widget.setEnabled(enabled)

##################################################################
# Вывод данных на закладки одного или двух QTabWidget            #
# на входе словарь, полученный в результате util_data.get_data() #
# имя листа: df                                                  #
##################################################################
def input_data_on_qtabwidget(width_table: int, data_config: DataConfig, data: dict, tabData: QTabWidget, tabInfo: QTabWidget | None) -> bool | None:
    if data is None or len(data) == 0:
        return False

    # Выводим данные на закладки
    for sheet_name, df in data.items():
        df = clear_df(df)
        if df.empty:
            continue
        cur_table = set_model_to_table(df, width_table)
        if cur_table is not None:
            tabData.addTab(cur_table, str(sheet_name))
            if tabInfo is not None and data_config is not None:
                # Создание закладок для информации 
                cur_ptxt_info = QPlainTextEdit()
                cur_ptxt_info.setReadOnly(True)
                cur_ptxt_info.setStyleSheet("background-color: transparent; border: none;")
                cur_ptxt_info.setPlainText(str(get_info_sheet_text(data_config, sheet_name)))
                tabInfo.addTab(cur_ptxt_info, str(sheet_name))
    return True
