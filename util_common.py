import time
import json
from datetime import datetime
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Callable
from dataclasses import dataclass, field, asdict
from zipfile import BadZipFile
from typing import Any
from util_data import ParserConfig, get_extension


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

##################
# Класс настроек #
##################
@dataclass
class AppConfig:
    common_config: CommonConfig = field(default_factory=CommonConfig)
    parser_config: ParserConfig = field(default_factory=ParserConfig)

    # Сохраняем текущие настройки в файл JSON
    def save_to_json(self, file_path: str = "config.json"):
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, ensure_ascii=False, indent=4)

    # Загружаем настройки из JSON
    @classmethod
    def load(cls, path: str = "config.json") -> "AppConfig":
        file = Path(path)
        if not file.exists():
            return cls()
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return cls()
        except (json.JSONDecodeError, OSError):
            return cls()

        return AppConfig(
                        common_config=CommonConfig.from_dict(data.get("common_config", {})),
                        parser_config=ParserConfig.from_dict(data.get("parser_config", {})),
                        )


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
    if isinstance(err, PermissionError):
        reason = "Файл открыт в другой программе (например, в Excel) или нет прав доступа."
        hint = "Попробуйте закрыть файл."
    elif isinstance(err, FileNotFoundError):
        reason = "Файл не найден — возможно, он был перемещен или удален."
        hint = "Проверьте путь к файлу."
    elif isinstance(err, ImportError):
        reason = f"В программе не установлена библиотека для движка «{engine}»."
        hint = f"Установите библиотеку для движка «{engine}»."
    elif isinstance(err, (BadZipFile, ValueError)) or "corrupt" in str(err).lower():
        reason = f"Файл поврежден или имеет нестандартную структуру для движка «{engine}»."
        hint = f"Попробуйте выбрать другой движок для «{ext}» в настройках программы."
    else:
        reason = f"Движок «{engine}» не смог распознать структуру файла ({type(err).__name__})."
        hint = f"Попробуйте выбрать другой движок для «{ext}» в настройках программы."

    return (
        f"Не удалось прочитать файл «{file_path}»:\n"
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
