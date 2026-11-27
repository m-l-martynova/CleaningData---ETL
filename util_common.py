import time
from datetime import datetime
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Callable
from zipfile import BadZipFile


###############################
# Определяем расширение файла #
###############################
def get_extension(file_path: str) -> str:
    return Path(file_path).suffix.lower()


#############################################################
# Получаем строку из вложенного списка (для bad_lines_list) #
#############################################################
def get_str_nested_list(nested: list) -> list:
    msg_list: list = [item for sublist in nested for item in sublist]
    #return "\n".join(s for s in msg_list)
    return msg_list



#################################
# Формируем сообщение об ошибке #
#################################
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


############################################
# Контекстный менеджер обертка             #
# (для вычисления времени тяжелой функции) #
############################################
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

# Использование:
#with progress_timer("Чтение датафрейма") as timer:
    #pass # Ваш pd.read_csv(...) - т.е. здесь тяжелый код

# Теперь время доступно в переменной:
#print("Сохраненное время:", timer["lead_time"])

"""
Предположим, у вас есть окно в PyQt с виджетом status_label (или QTextEdit).
Внутри метода кнопки или загрузки вы создаете маленькую функцию-обертку для обновления текста и передаете её в output_func:

from PyQt5.QtWidgets import QApplication  # или PyQt6 / PySide6
from util_progress import progress_timer

class MainWindow(QMainWindow):
    # ... ваш код инициализации окна ...

    def load_data(self):
        # 1. Создаем функцию вывода специально для виджета
        def update_ui(message: str):
            self.status_label.setText(message)
            QApplication.processEvents()  # Заставляем окно перерисоваться прямо сейчас

        # 2. Передаем эту функцию в наш таймер
        with progress_timer("Чтение датафрейма", output_func=update_ui) as timer:
            df = pd.read_csv("heavy_data.csv")

        print(f"Готово за {timer['lead_time']} сек.")


Вся строчка состоит из четырех элементов:
python
output_func: Callable[[str], None] = print
Используйте код с осторожностью.
1. output_func — имя параметра, которое вы придумали сами. Внутри кода progress_timer вы будете вызывать её как обычную функцию: output_func("текст").
2. : Callable[...] — подсказка типа (импортируется из модуля typing). Слово Callable буквально переводится как «вызываемый объект» — то есть функция или метод, к которому можно приписать круглые скобки ().
3. [[str], None] — описание «входа» и «выхода» этой функции в формате Callable[[аргументы], возвращаемое_значение]:
	• [str] (внутренние квадратные скобки) — список типов аргументов, которые принимает функция. Здесь написано [str], значит функция принимает один аргумент типа строка. Если бы функция принимала строку и число, было бы [str, int].
	• None — то, что функция возвращает через return. Функции вроде print() или label.setText() просто выводят текст и ничего не возвращают, поэтому пишем None.
4. = print — значение по умолчанию. Обратите внимание, что print написан без скобок: мы передаем саму функцию как инструмент, а не вызываем её прямо сейчас. Если при вызове progress_timer("Загрузка") вы не укажете output_func=..., сработает стандартный print.

"""
