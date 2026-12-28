import time
from datetime import datetime
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Callable
from zipfile import BadZipFile
from collections.abc import Mapping
from typing import Any


EXCEL_EXTENSIONS = {".xls", ".xlsx", ".xlsm", ".xlsb", ".xlt", ".xltx", ".xltm"}

# Определяем расширение файла
# ===========================
def get_extension(file_path: str) -> str:
    return Path(file_path).suffix.lower()


# Проверяем что последовательность не пустая
# ==========================================
def all_values_non_empty(
                          data: Mapping[Any, Any],
                          expected_type: type | tuple[type, ...] = list,
                        ) -> bool:
    return bool(data) and all(
        isinstance(value, expected_type) and bool(value)
        for value in data.values()
    )


# Формируем сообщение об ошибке
# =============================
def format_read_error(err: Exception, file_path: str, engine: str) -> str:
    ext = get_extension(file_path) if file_path else ''

    # Достаем вложенное исключение, если библиотека (например, xlsxwriter) обернула его в свое
    inner_err = err.args[0] if getattr(err, "args", None) and isinstance(err.args[0], Exception) else err
    err_str = str(err).lower()

    if isinstance(inner_err, PermissionError):
        reason = f"Возможно файл открыт в другой программе или нет прав доступа.\nПолный текст ошибки: {err}"
        hint = "Попробуйте закрыть файл."
    elif isinstance(inner_err, FileNotFoundError):
        reason = f"Возможно файл не найден — он был перемещен или удален.\nПолный текст ошибки: {err}"
        hint = "Проверьте путь к файлу."
    elif isinstance(inner_err, ImportError):
        reason = f"Возможно программе не установлена библиотека для движка «{engine}».\nПолный текст ошибки: {err}"
        hint = f"Установите библиотеку для движка «{engine}»."
    elif isinstance(inner_err, (BadZipFile, ValueError)) or "corrupt" in err_str:
        reason = f"Возможно файл поврежден или имеет нестандартную структуру для движка «{engine}».\nПолный текст ошибки: {err}"
        hint = f"Попробуйте выбрать другой движок для «{ext}» в настройках программы."
    elif isinstance(inner_err, AttributeError):
        reason = f"Возможно не удалось преобразовать данные.\nПолный текст ошибки: {err}"
        hint = ("Если Вы сохраняете файл, то попробуйте убрать галочку «Преобразовывать строки в даты» или сменить тип файла. "
                "Если загружаете файл, то попробуйте сменить движок.")
    elif isinstance(inner_err, MemoryError) or "memory" in err_str or getattr(inner_err, "errno", None) == 12:
        reason = f"Недостаточно оперативной памяти для обработки файла.\nПолный текст ошибки: {err}"
        hint = "Закройте лишние программы или попробуйте использовать движок «xlsxwriter» (при записи) / формат «.csv»."
    else:
        reason = f"Возникла ошибка: {err}"
        hint = ''

    return (
        f"Работа с файлом «{file_path}» не удалась:\n"
        f"{reason}\n\n"
        f"{hint}"
    )


# Контекстный менеджер обертка
# (для вычисления времени тяжелой функции)
# ========================================
@contextmanager
def progress_timer(task_name: str = "Загрузка", verbose: bool = True, output_func: Callable[[str], None] = print):
    result = {"lead_time": 0.00}
    start_clock = datetime.now().strftime("%H:%M:%S")
    start_perf = time.perf_counter()
    if verbose:
        output_func(f"Начало работы '{task_name}': {start_clock}")
    try:
        yield result
    finally:
        result["lead_time"] = round(time.perf_counter() - start_perf, 2)
        if verbose:
            output_func(f"Операция: {task_name}, завершена! Время: {result['lead_time']} сек.")

# Получаем уникальное имя файла
# =============================
def get_unique_path(file_path: str | Path) -> str:
    path = Path(file_path)
    if not path.exists():
        return path.as_posix()
    counter = 1
    while True:
        # path.stem — имя без расширения, path.suffix — расширение (например, '.txt')
        new_path = path.with_name(f"{path.stem}_{counter}{path.suffix}")
        if not new_path.exists():
            return new_path.as_posix()
        counter = counter + 1


# Заменяем расширения файла Excel на .xlsx
def normalize_excel_path(file_path: str | Path) -> str:
    path = Path(file_path)
    # Проверяем расширение в нижнем регистре (на случай .XLS или .Xlsx)
    if path.suffix.lower() in EXCEL_EXTENSIONS:
        path = path.with_suffix(".xlsx")
    return path.as_posix()


# Заменяем расширение файла на правильное
# =======================================
def normalize_save_path(file_path: str | Path, ext: str, overwrite: bool = True) -> str:
    path = Path(file_path)
    clean_ext = f".{ext.lstrip('.').lower()}"

    # Проверяем, было ли расширение изначально правильным
    ext_was_valid = (path.suffix.lower() == clean_ext)
    if not ext_was_valid:
        path = path.with_suffix(clean_ext)

    # Если файл не существует ИЛИ пользователь уже подтвердил перезапись именно этого файла:
    if not path.exists() or (overwrite and ext_was_valid):
        return path.as_posix()

    # Иначе подбираем уникальное имя (_1, _2...)
    counter = 1
    while True:
        new_path = path.with_name(f"{path.stem}_{counter}{path.suffix}")
        if not new_path.exists():
            return new_path.as_posix()
        counter = counter + 1

# Проверка на дубли
# =================
def check_unique_string_list(str_list: list[str]) -> bool:
    return len(set(str_list)) == len(str_list)

