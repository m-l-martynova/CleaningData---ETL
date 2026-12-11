# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'choice_sheets.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractButton, QAbstractItemView, QApplication, QDialog,
    QDialogButtonBox, QFrame, QHBoxLayout, QLabel,
    QListView, QSizePolicy, QVBoxLayout, QWidget)

class Ui_DialogChoiceSheets(object):
    def setupUi(self, DialogChoiceSheets):
        if not DialogChoiceSheets.objectName():
            DialogChoiceSheets.setObjectName(u"DialogChoiceSheets")
        DialogChoiceSheets.resize(400, 300)
        self.verticalLayout = QVBoxLayout(DialogChoiceSheets)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.label = QLabel(DialogChoiceSheets)
        self.label.setObjectName(u"label")

        self.verticalLayout.addWidget(self.label)

        self.frChoice = QFrame(DialogChoiceSheets)
        self.frChoice.setObjectName(u"frChoice")
        self.frChoice.setStyleSheet(u"/* \u0417\u0430\u0434\u0430\u0435\u043c \u044d\u0444\u0444\u0435\u043a\u0442 \u0443\u0433\u043b\u0443\u0431\u043b\u0435\u043d\u0438\u044f \u0434\u043b\u044f \u0441\u0430\u043c\u043e\u0439 \u043f\u0430\u043d\u0435\u043b\u0438 \u0432\u0438\u0434\u0436\u0435\u0442\u0430 */\n"
"QTabWidget::pane {\n"
"    border: 1px solid #7a7a7a;        /* \u0422\u0435\u043c\u043d\u0430\u044f \u0432\u0435\u0440\u0445\u043d\u044f\u044f/\u043b\u0435\u0432\u0430\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 */\n"
"    border-bottom: 1px solid #ffffff; /* \u0421\u0432\u0435\u0442\u043b\u0430\u044f \u043d\u0438\u0436\u043d\u044f\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 (\u0431\u043b\u0438\u043a) */\n"
"    border-right: 1px solid #ffffff;  /* \u0421\u0432\u0435\u0442\u043b\u0430\u044f \u043f\u0440\u0430\u0432\u0430\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 (\u0431\u043b\u0438\u043a) */\n"
"    background-color: #f0f0f0;        /* \u0426\u0432\u0435\u0442 \u0444\u043e\u043d\u0430 \u0432\u043d\u0443\u0442\u0440\u0438 \u043f"
                        "\u0430\u043d\u0435\u043b\u0438 */\n"
"}")
        self.frChoice.setFrameShape(QFrame.Shape.StyledPanel)
        self.frChoice.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout = QHBoxLayout(self.frChoice)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.lstvChoice = QListView(self.frChoice)
        self.lstvChoice.setObjectName(u"lstvChoice")
        self.lstvChoice.setStyleSheet(u"border: none")
        self.lstvChoice.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.lstvChoice.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)

        self.horizontalLayout.addWidget(self.lstvChoice)


        self.verticalLayout.addWidget(self.frChoice)

        self.buttonBox = QDialogButtonBox(DialogChoiceSheets)
        self.buttonBox.setObjectName(u"buttonBox")
        self.buttonBox.setOrientation(Qt.Orientation.Horizontal)
        self.buttonBox.setStandardButtons(QDialogButtonBox.StandardButton.Cancel|QDialogButtonBox.StandardButton.Ok)

        self.verticalLayout.addWidget(self.buttonBox)


        self.retranslateUi(DialogChoiceSheets)
        self.buttonBox.rejected.connect(DialogChoiceSheets.reject)

        QMetaObject.connectSlotsByName(DialogChoiceSheets)
    # setupUi

    def retranslateUi(self, DialogChoiceSheets):
        DialogChoiceSheets.setWindowTitle(QCoreApplication.translate("DialogChoiceSheets", u"\u0412\u044b\u0431\u043e\u0440 \u043b\u0438\u0441\u0442\u043e\u0432 \u0434\u043b\u044f \u0437\u0430\u0433\u0440\u0443\u0437\u043a\u0438", None))
        self.label.setText(QCoreApplication.translate("DialogChoiceSheets", u"\u0412\u044b\u0431\u0435\u0440\u0438\u0442\u0435 \u043b\u0438\u0441\u0442\u044b, \u043a\u043e\u0442\u043e\u0440\u044b\u0435 \u0442\u0440\u0435\u0431\u0443\u0435\u0442\u0441\u044f \u0437\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c:", None))
    # retranslateUi

