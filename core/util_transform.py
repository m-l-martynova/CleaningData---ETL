from typing import cast

import pandas as pd
import numpy as np
from PySide6.QtCore import QItemSelection, QItemSelectionModel
from PySide6.QtWidgets import QTableView

from core.data_to_pandas import DataToPandas


# region Фильтрация
# =================

# Создать маску из df
# ===================
def create_mask(df_source: pd.DataFrame, words: set[str], count_matches: int = 1) -> pd.Series:
    if df_source.empty or not words:
        return pd.Series(False, index=df_source.index, dtype=bool)

    if count_matches <= 0:
        count_matches = 1

    # Считаем по столбцам, а не по 2.66 млн строк (столбцов всего 10-30!)
    non_empty_counts = np.zeros(len(df_source), dtype=np.int32)
    match_counts = np.zeros(len(df_source), dtype=np.int32)

    for col in df_source.columns:
        s = df_source[col]
        # Пропускаем полностью пустые столбцы мгновенно
        if s.isna().all():
            continue

        # Приводим только непустые значения столбца к нижнему регистру без пробелов
        s_clean = s.dropna().astype(str).str.strip().str.lower()
        s_clean = s_clean[s_clean != '']

        if s_clean.empty:
            continue

        # Отмечаем непустые ячейки в этом столбце
        valid_pos = df_source.index.get_indexer(s_clean.index)
        non_empty_counts[valid_pos] += 1

        # Проверяем вхождение в множество words на уровне C (isin)
        matched_pos = valid_pos[s_clean.isin(words).to_numpy()]
        match_counts[matched_pos] += 1

    has_cells = non_empty_counts > 0
    is_duplicate = has_cells & ((match_counts == non_empty_counts) | (match_counts >= count_matches))
    return pd.Series(is_duplicate, index=df_source.index, dtype=bool)


def _create_mask(df_source: pd.DataFrame, words: set[str], count_matches: int = 1) -> pd.Series:
    mask_list = []
    if count_matches == 0:
        count_matches = 1
    for row in df_source.itertuples(index=False, name=None):
        cells = [str(cell).lower() for cell in row if pd.notna(cell) and str(cell).strip() != '']
        if not cells:
            mask_list.append(False)
            continue
        matches = sum(1 for cell in cells if cell in words)
        is_duplicate = (matches == len(cells)) or (matches>=count_matches)
        mask_list.append(is_duplicate)
    return pd.Series(mask_list, index = df_source.index, dtype=bool)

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



# endregion
