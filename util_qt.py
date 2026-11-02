from PySide6.QtWidgets import QTableView, QHeaderView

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