import time
from datetime import datetime
from contextlib import contextmanager
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


########################
# Класс общих настроек #
########################
@dataclass
class CommonConfig:
    auto_save: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CommonConfig":
        valid = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**valid)



#############################################################
# Получаем строку из вложенного списка (для bad_lines_list) #
#############################################################
def get_str_nested_list(nested: list) -> str:
    msg_list: list = [item for sublist in nested for item in sublist]
    return "\n".join(s for s in msg_list)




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
