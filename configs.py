import json
import sys
from dataclasses import dataclass, field, asdict
from typing import Any
from pathlib import Path


####################################################
# Структура словаря с обзорной информацией о файле #
####################################################
@dataclass
class DataConfig:
    file_type: str = '' # Excel или CSV
    file_path: str = ''
    review_status: bool = False
    message: str = ''
    engine: str = ''
    search_dimension: bool = True
    csv_encoding: str = "utf-8"
    csv_separator: str = ";"
    csv_has_header: bool = False
    vba_macros: bool = False
    # Одинаковая структура всех листов Excel
    same_structure: bool = False
    # Объединять листы Excel
    concat : bool = False
    # Автоопределение типов при dtype=None или Исходные значения без преобразования dtype=object
    dtype: type[Any] | str | None = None
    # Информация о листах Excel (словарь) имя листа: (количество строк, количество столбцов)
    # ИЛИ (если размерность не определяли) имя листа: ('не определено', 'не определено')
    # текущие листы (все или выделенные для предпросмотра)
    # для объединенного Excel или для CSV (один объект списка) file_name: (количество строк, количество столбцов)
    sheets_dict: dict[str, tuple[Any, Any]] = field(default_factory=dict)
    # все листы (только для Excel)
    old_sheets_dict: dict[str, tuple[Any, Any]] = field(default_factory=dict)
    # Строки выделенные пользователем как изначальный заголовок
    # имя листа: [список строк] # file_name: [список строк]
    rows_old_headers: dict[str, list | None] = field(default_factory=dict)
    # Новый заголовок
    # имя_листа: [список имен колонок] # file_name: [список имен колонок]
    new_headers: dict[str, list | None] = field(default_factory=dict)
    # Список колонок для загрузки (если пользователь выделил и удалил колонки)
    # имя_листа: [список индексов колонок] # file_name: [список индексов колонок]
    columns_load: dict[str, list | None] = field(default_factory=dict)
    # Список исходных колонок до удаления (на всякий случай - пока не использую)
    # имя_листа: [список индексов колонок] # file_name: [список индексов колонок]
    columns: dict[str, list | None] = field(default_factory=dict)

    # Возвращает копию словаря с информацией о листах
    # (написано для получения all_sheets_dict)
    def copy_sheets_list(self) -> dict[str, tuple[Any, Any]]:
        return {sheets_name: (c, r) for sheets_name, (c, r) in self.sheets_dict.items()}

    # Имя файла CSV (используется в качестве ключа в словарях)
    @property
    def file_name(self) -> str:
        return Path(self.file_path).name if self.file_path else ''


###########################
# Настроеки чтения файлов #
###########################
@dataclass
class ParserConfig:
    use_engines_default: bool = True
    excel_engine = "openpyxl"
    xlsx_engine: str = "openpyxl"
    xls_engine: str = "xlrd"
    xlsb_engine: str = "calamine"
    xlsm_engine: str = "calamine"
    csv_engine: str = "python"
    ods_engine: str = "odf"
    # Количество строк для предпросмотра с учетом пустых строк
    count_rows_preview: int | None = 30
    # Количество строк для загрузки в главном окне
    count_rows: int | None = None
    search_dimension: bool = True
    big_excel_size: int = 15
    dtype: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ParserConfig":
        valid = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**valid)


def get_project_subpath(folder_name: str = "") -> str:
    """Возвращает абсолютный путь к подпапке в корне проекта (или рядом с .exe)."""
    if getattr(sys, "frozen", False):
        project_root = Path(sys.executable).resolve().parent
    else:
        # Настройте количество .parent под вашу структуру папок
        project_root = Path(__file__).resolve().parent

    return str(project_root / folder_name) if folder_name else str(project_root)

###############################
# Настроеки сохранения файлов #
###############################
@dataclass
class SaveConfig:
    file_path = ''
    engine = ''
    xlsx_engine_save: str = "xlsxwriter"
    xlsm_engine_save: str = "openpyxl"
    ods_engine_save: str = "odf"
    big_excel_size_save: int = 2
    convert_string_dates: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SaveConfig":
        valid = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**valid)


########################
# Класс общих настроек #
########################
@dataclass
class CommonConfig:
    auto_save: bool = False # пока не делала
    open_last_dir : bool = False
    config_dir: str = ""
    default_load_dir: str = ""
    default_save_dir: str = ""
    last_dir: str = ""


    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CommonConfig":
        valid = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**valid)

#############################
# Класс настроек приложения #
#############################
@dataclass
class AppConfig:
    common: CommonConfig = field(default_factory=CommonConfig)
    parser: ParserConfig = field(default_factory=ParserConfig)
    save: SaveConfig = field(default_factory=SaveConfig)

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
                        common=CommonConfig.from_dict(data.get("common", {})),
                        parser=ParserConfig.from_dict(data.get("parser", {})),
                        save=SaveConfig.from_dict(data.get("save", {})),
                        )
