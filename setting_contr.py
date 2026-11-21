from views import DialogSettings
from util_common import AppConfig
from PySide6.QtWidgets import QWidget, QCheckBox, QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QMessageBox

#####################################
#####################################
## Контроллер настроек ##
#####################################
#####################################
class DialogSettingsController:
    WIDGET_TYPES = (QCheckBox, QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox)
    ENGINE_DICT = {
                    'xlsx': ('openpyxl', 'calamine'),
                    'xls': ('xlrd', 'calamine'),
                    'xlsb': ('calamine', 'pyxlsb'),
                    'xlsm': ('calamine', 'openpyxl'),
                    'csv': ('python', 'c', 'pyarrow'),
                    'ods': ('odf', 'calamine'),
                    }
    def __init__(self, dialog_view: DialogSettings, app_config: AppConfig):
        self.view = dialog_view
        self.app_config = app_config

        self.init_engine_combos(self.view.sheetParsing)
        self.load_config_to_widgets(self.view.sheetParsing, self.app_config.parser_config)

        # Обработчики чекбоксов
        self.view.use_engines_default.toggled.connect(self.on_use_engines_default_toggled)
        self.view.chb_count_rows_preview.toggled.connect(self.on_chb_count_rows_preview_toggled)
        self.view.chb_count_rows.toggled.connect(self.on_chb_count_rows_toggled)

        # Обработчики кнопок
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)


    #################################################
    # Загружаем данные в виджеты из объекта конфига #
    #################################################
    def load_config_to_widgets(self, container: QWidget, config_obj: object) -> None:
        for widget in container.findChildren(QWidget):
            if not isinstance(widget, self.WIDGET_TYPES):
                continue
            name = widget.objectName()
            if not hasattr(config_obj, name):
                continue

            value = getattr(config_obj, name)

            if isinstance(widget, QCheckBox):
                widget.setChecked(bool(value))
            elif isinstance(widget, QLineEdit):
                text = str(value) if str(value).isdigit() else ''
                widget.setText(text)
            elif isinstance(widget, (QSpinBox, QDoubleSpinBox)):
                widget.setValue(value)
            elif isinstance(widget, QComboBox):
                widget.setCurrentText(str(value))

        self.on_use_engines_default_toggled(self.view.use_engines_default.isChecked())
        self.view.chb_count_rows_preview.setChecked(not self.app_config.parser_config.count_rows_preview)
        self.on_chb_count_rows_preview_toggled(self.view.chb_count_rows_preview.isChecked())
        self.view.chb_count_rows.setChecked(not self.app_config.parser_config.count_rows)
        self.on_chb_count_rows_toggled(self.view.chb_count_rows.isChecked())

    ###################################
    # Сохраняем настройки из виджетов #
    ###################################
    def save_widgets_to_config(self, container: QWidget, config_obj: object) -> None:
        for widget in container.findChildren(QWidget):
            if not isinstance(widget, self.WIDGET_TYPES):
                continue
            name = widget.objectName()
            if not hasattr(config_obj, name):
                continue

            if isinstance(widget, QCheckBox):
                value = widget.isChecked()
            elif isinstance(widget, QLineEdit):
                text = widget.text().strip()
                value = int(widget.text()) if text.isdigit() else None
            elif isinstance(widget, (QSpinBox, QDoubleSpinBox)):
                value = widget.value()
            elif isinstance(widget, QComboBox):
                value = widget.currentText()

            setattr(config_obj, name, value)


    #######################
    # Получаем app_comfig #
    #######################
    def get_app_config(self) -> AppConfig:
        return self.app_config


    ##########################################
    # Заполняем QComboBox вариантами движков #
    ##########################################
    def init_engine_combos(self, container: QWidget) -> None:
        for combo in container.findChildren(QComboBox):
            ext = combo.objectName().replace("_engine", "")
            if ext in self.ENGINE_DICT:
                combo.clear()
                combo.addItems(self.ENGINE_DICT[ext])


    ########################################################
    # Обработчк чекбокса Использовать движки по умолчанию #
    ########################################################
    def on_use_engines_default_toggled(self, checked: bool):
        for combo in self.view.frEngine.findChildren(QComboBox):
            combo.setEnabled(not checked)

    #############################################
    # Обработчки чекбоксов про количество строк #
    #############################################
    def on_chb_count_rows_preview_toggled(self, checked: bool):
        self.view.count_rows_preview.setEnabled(not checked)
        if checked:
            self.view.count_rows_preview.setText('')

    def on_chb_count_rows_toggled(self, checked: bool):
        self.view.count_rows.setEnabled(not checked)
        if checked:
            self.view.count_rows.setText('')

    ########################
    # Обработчик кнопки OK #
    ########################
    def on_ok_clicked(self):
        try:
            self.save_widgets_to_config(self.view.sheetParsing, self.app_config.parser_config)
            self.app_config.save_to_json()
            self.view.accept()
        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При сохранении настроек произошла ошибка:\n{e}')


    ############################
    # Обработчик кнопки Cancel #
    ############################
    def on_cancel_clicked(self):
        self.view.reject()
