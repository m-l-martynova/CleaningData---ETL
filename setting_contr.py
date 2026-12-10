from views import DialogSettings
from configs import AppConfig
from PySide6.QtCore import QObject
from PySide6.QtWidgets import (QWidget, QCheckBox, QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox,
                               QMessageBox, QFileDialog, QPushButton, QLabel)

#####################################
#####################################
## Контроллер настроек ##
#####################################
#####################################
class DialogSettingsController(QObject):
    WIDGET_TYPES = (QCheckBox, QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox)
    ENGINE_LOAD_DICT = {
                    'xlsx': ('openpyxl', 'calamine'),
                    'xls': ('xlrd', 'calamine'),
                    'xlsb': ('calamine', 'pyxlsb'),
                    'xlsm': ('calamine', 'openpyxl'),
                    'csv': ('python', 'c', 'pyarrow'),
                    'ods': ('odf', 'calamine'),
                    }
    ENGINE_SAVE_DICT = { 'xlsx': ('xlsxwriter', 'openpyxl'), }
    def __init__(self, dialog_view: DialogSettings, app_config: AppConfig, parent = None):
        super().__init__(parent)
        self.view = dialog_view
        self.app_config = app_config

        self.init_engine_parser_combos(self.view.frEngine)
        self.view.xlsx_engine_save.addItems(self.ENGINE_SAVE_DICT['xlsx'])
        self.load_config_to_widgets(self.view.sheetParsing, self.app_config.parser)
        self.load_config_to_widgets(self.view.sheetSave, self.app_config.save)
        self.load_config_to_widgets(self.view.sheetCommon, self.app_config.common)

        # Обработчики чекбоксов
        self.view.use_engines_default.toggled.connect(self.on_use_engines_default_toggled)
        self.view.chb_count_rows_preview.toggled.connect(self.on_chb_count_rows_preview_toggled)
        self.view.chb_count_rows.toggled.connect(self.on_chb_count_rows_toggled)

        # Обработчик выбора папки на закладке Общие
        for btn in self.view.frFolders.findChildren(QPushButton):
            btn.clicked.connect(self.on_choice_folder)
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
                # ДВА ВАРИАНТА: для цифр и строк (через tag)
                tag_edit = widget.property('tag')
                text = value if tag_edit is not None else str(value) if str(value).isdigit() else ''
                widget.setText(text)
            elif isinstance(widget, (QSpinBox, QDoubleSpinBox)):
                widget.setValue(value)
            elif isinstance(widget, QComboBox):
                widget.setCurrentText(str(value))

        # Для ParserConfig
        self.on_use_engines_default_toggled(self.view.use_engines_default.isChecked())
        self.view.chb_count_rows_preview.setChecked(not self.app_config.parser.count_rows_preview)
        self.on_chb_count_rows_preview_toggled(self.view.chb_count_rows_preview.isChecked())
        self.view.chb_count_rows.setChecked(not self.app_config.parser.count_rows)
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
                # ДВА ВАРИАНТА: для цифр и строк (через tag)
                text = widget.text().strip()
                tag_edit = widget.property('tag')
                value = widget.text() if tag_edit is not None else int(widget.text()) if text.isdigit() else None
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
    def init_engine_parser_combos(self, container: QWidget) -> None:
        for combo in container.findChildren(QComboBox):
            ext = combo.objectName().replace("_engine", "")
            if ext in self.ENGINE_LOAD_DICT:
                combo.clear()
                combo.addItems(self.ENGINE_LOAD_DICT[ext])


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

    ###############
    # Выбор папки #
    ###############
    def on_choice_folder(self):
        btn = self.sender()
        if not isinstance(btn, QPushButton):
            return
        tag_btn = btn.property('tag')
        link_edit: QLineEdit | None = next((edit for edit in self.view.sheetCommon.findChildren(QLineEdit) if edit.property('tag')==tag_btn), None)
        link_label: QLabel | None = next((label for label in self.view.sheetCommon.findChildren(QLabel) if label.property('tag')==tag_btn), None)
        title: str = link_label.text() if link_label else 'Выбор папки'
        folder = QFileDialog.getExistingDirectory(self.view, title, dir='')
        if link_edit and folder:
            link_edit.setText(folder)


    ########################
    # Обработчик кнопки OK #
    ########################
    def on_ok_clicked(self):
        try:
            self.save_widgets_to_config(self.view.sheetParsing, self.app_config.parser)
            self.save_widgets_to_config(self.view.sheetSave, self.app_config.save)
            self.save_widgets_to_config(self.view.sheetCommon, self.app_config.common)
            self.app_config.save_to_json()
            self.view.accept()
        except Exception as e:
            QMessageBox.critical(self.view, 'Ошибка', f'При сохранении настроек произошла ошибка:\n{e}')


    ############################
    # Обработчик кнопки Cancel #
    ############################
    def on_cancel_clicked(self):
        self.view.reject()
