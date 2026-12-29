from typing import cast

from PySide6.QtCore import Qt, QObject
from PySide6.QtWidgets import QLabel, QLineEdit, QVBoxLayout, QMessageBox, QHeaderView

from core.views import DialogInsertRow
from core.util_common import check_unique_string_list

# region Контроллер редактирования строк
# ======================================

class DialogInsertRowController(QObject):
    def __init__(self,
                 dialog_view: DialogInsertRow,
                 header: QHeaderView,
                 may_be_empty: bool = True,
                 unique: bool = True,
                 parent=None,
                 ):
        super().__init__(parent)
        self.view = dialog_view
        self.header: QHeaderView = header
        # Флаг - могут быть пустые поля (на переспективу расширения settings)
        self.may_be_empty: bool = may_be_empty
        # Флаг - все поля уникальные
        self.unique = unique
        # Словарь имя колонки: поле ввода
        self.columns_edits_dict: dict[str, QLineEdit] = {}
        self.data_dict: dict[str, str] = {}
        self.msg_error = 'Заполните хотя бы одну строку.' if self.may_be_empty else 'Данные заполнены не полностью.'
        model = header.model()

        layout = cast(QVBoxLayout, self.view.frMainControl.layout())
        for col in range(header.count()):
            col_name = model.headerData(col, Qt.Orientation.Horizontal)
            label = QLabel(col_name)
            edit = QLineEdit()
            layout.addWidget(label)
            layout.addWidget(edit)
            self.columns_edits_dict[col_name] = edit
            self.data_dict[col_name] = ''
        first_edit = self.columns_edits_dict[model.headerData(0, Qt.Orientation.Horizontal)]
        first_edit.setFocus()

        # Обработчики кнопок
        self.view.btnOK.clicked.connect(self.on_ok_clicked)
        self.view.btnCancel.clicked.connect(self.on_cancel_clicked)

    # Кнопка OK
    # =========
    def on_ok_clicked(self):
        for col_name, edit in self.columns_edits_dict.items():
            self.data_dict[col_name] = edit.text().strip()
        if self.unique and not check_unique_string_list(list(self.data_dict.values())):
            QMessageBox.critical(self.view, 'Ошибка', 'Значения не должны повторяться.')
            return
        has_data = any(self.data_dict.values()) if self.may_be_empty else all(self.data_dict.values())
        if not has_data:
            QMessageBox.critical(self.view, 'Ошибка', self.msg_error)
            return
        self.view.accept()

    # Кнопка Cancel
    # =============
    def on_cancel_clicked(self):
        self.view.reject()
