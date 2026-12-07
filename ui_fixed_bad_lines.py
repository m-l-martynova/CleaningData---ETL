# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'fixed_bad_lines.ui'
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
from PySide6.QtWidgets import (QApplication, QDialog, QFrame, QHBoxLayout,
    QHeaderView, QPlainTextEdit, QPushButton, QRadioButton,
    QSizePolicy, QTableView, QVBoxLayout, QWidget)

class Ui_FixedBadLines(object):
    def setupUi(self, FixedBadLines):
        if not FixedBadLines.objectName():
            FixedBadLines.setObjectName(u"FixedBadLines")
        FixedBadLines.resize(511, 342)
        self.verticalLayout = QVBoxLayout(FixedBadLines)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.frTop = QFrame(FixedBadLines)
        self.frTop.setObjectName(u"frTop")
        self.frTop.setStyleSheet(u"/* \u0417\u0430\u0434\u0430\u0435\u043c \u044d\u0444\u0444\u0435\u043a\u0442 \u0443\u0433\u043b\u0443\u0431\u043b\u0435\u043d\u0438\u044f \u0434\u043b\u044f \u0441\u0430\u043c\u043e\u0439 \u043f\u0430\u043d\u0435\u043b\u0438 \u0432\u0438\u0434\u0436\u0435\u0442\u0430 */\n"
"QTabWidget::pane {\n"
"    border: 1px solid #7a7a7a;        /* \u0422\u0435\u043c\u043d\u0430\u044f \u0432\u0435\u0440\u0445\u043d\u044f\u044f/\u043b\u0435\u0432\u0430\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 */\n"
"    border-bottom: 1px solid #ffffff; /* \u0421\u0432\u0435\u0442\u043b\u0430\u044f \u043d\u0438\u0436\u043d\u044f\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 (\u0431\u043b\u0438\u043a) */\n"
"    border-right: 1px solid #ffffff;  /* \u0421\u0432\u0435\u0442\u043b\u0430\u044f \u043f\u0440\u0430\u0432\u0430\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 (\u0431\u043b\u0438\u043a) */\n"
"    background-color: #f0f0f0;        /* \u0426\u0432\u0435\u0442 \u0444\u043e\u043d\u0430 \u0432\u043d\u0443\u0442\u0440\u0438 \u043f"
                        "\u0430\u043d\u0435\u043b\u0438 */\n"
"}")
        self.frTop.setFrameShape(QFrame.Shape.StyledPanel)
        self.frTop.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout = QHBoxLayout(self.frTop)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.frMainControl = QFrame(self.frTop)
        self.frMainControl.setObjectName(u"frMainControl")
        self.frMainControl.setFrameShape(QFrame.Shape.StyledPanel)
        self.frMainControl.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_3 = QVBoxLayout(self.frMainControl)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(5, 5, 5, 5)
        self.tFixedData = QTableView(self.frMainControl)
        self.tFixedData.setObjectName(u"tFixedData")

        self.verticalLayout_3.addWidget(self.tFixedData)


        self.horizontalLayout.addWidget(self.frMainControl)

        self.frInfo = QFrame(self.frTop)
        self.frInfo.setObjectName(u"frInfo")
        self.frInfo.setMinimumSize(QSize(0, 0))
        self.frInfo.setMaximumSize(QSize(16777215, 16777215))
        self.frInfo.setFrameShape(QFrame.Shape.StyledPanel)
        self.frInfo.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_4 = QVBoxLayout(self.frInfo)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.verticalLayout_4.setContentsMargins(5, 5, 5, 5)
        self.ptxtInfo = QPlainTextEdit(self.frInfo)
        self.ptxtInfo.setObjectName(u"ptxtInfo")
        self.ptxtInfo.setStyleSheet(u"background-color: transparent; border: none;")
        self.ptxtInfo.setReadOnly(True)

        self.verticalLayout_4.addWidget(self.ptxtInfo)

        self.frRadioButton = QFrame(self.frInfo)
        self.frRadioButton.setObjectName(u"frRadioButton")
        self.frRadioButton.setMinimumSize(QSize(0, 20))
        self.frRadioButton.setFrameShape(QFrame.Shape.StyledPanel)
        self.frRadioButton.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_4 = QHBoxLayout(self.frRadioButton)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.horizontalLayout_4.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.rbEditNotFixed = QRadioButton(self.frRadioButton)
        self.rbEditNotFixed.setObjectName(u"rbEditNotFixed")
        self.rbEditNotFixed.setChecked(True)

        self.verticalLayout_2.addWidget(self.rbEditNotFixed)

        self.rbEditFixed = QRadioButton(self.frRadioButton)
        self.rbEditFixed.setObjectName(u"rbEditFixed")

        self.verticalLayout_2.addWidget(self.rbEditFixed)

        self.rbEditSource = QRadioButton(self.frRadioButton)
        self.rbEditSource.setObjectName(u"rbEditSource")

        self.verticalLayout_2.addWidget(self.rbEditSource)

        self.rbEditRow = QRadioButton(self.frRadioButton)
        self.rbEditRow.setObjectName(u"rbEditRow")

        self.verticalLayout_2.addWidget(self.rbEditRow)


        self.horizontalLayout_4.addLayout(self.verticalLayout_2)


        self.verticalLayout_4.addWidget(self.frRadioButton)

        self.btnEdit = QPushButton(self.frInfo)
        self.btnEdit.setObjectName(u"btnEdit")
        self.btnEdit.setEnabled(True)

        self.verticalLayout_4.addWidget(self.btnEdit)


        self.horizontalLayout.addWidget(self.frInfo)

        self.horizontalLayout.setStretch(0, 1)

        self.verticalLayout.addWidget(self.frTop)

        self.frBottom = QFrame(FixedBadLines)
        self.frBottom.setObjectName(u"frBottom")
        self.frBottom.setMinimumSize(QSize(0, 40))
        self.frBottom.setFrameShape(QFrame.Shape.StyledPanel)
        self.frBottom.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_2 = QHBoxLayout(self.frBottom)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.frame = QFrame(self.frBottom)
        self.frame.setObjectName(u"frame")
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)

        self.horizontalLayout_2.addWidget(self.frame)

        self.frButtons = QFrame(self.frBottom)
        self.frButtons.setObjectName(u"frButtons")
        self.frButtons.setFrameShape(QFrame.Shape.StyledPanel)
        self.frButtons.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_3 = QHBoxLayout(self.frButtons)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.btnOK = QPushButton(self.frButtons)
        self.btnOK.setObjectName(u"btnOK")

        self.horizontalLayout_3.addWidget(self.btnOK)

        self.btnCancel = QPushButton(self.frButtons)
        self.btnCancel.setObjectName(u"btnCancel")

        self.horizontalLayout_3.addWidget(self.btnCancel)


        self.horizontalLayout_2.addWidget(self.frButtons)

        self.horizontalLayout_2.setStretch(0, 1)

        self.verticalLayout.addWidget(self.frBottom)

        self.verticalLayout.setStretch(0, 1)

        self.retranslateUi(FixedBadLines)

        QMetaObject.connectSlotsByName(FixedBadLines)
    # setupUi

    def retranslateUi(self, FixedBadLines):
        FixedBadLines.setWindowTitle(QCoreApplication.translate("FixedBadLines", u"\u0420\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442 \u0438\u0441\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u0438\u044f \u0431\u0438\u0442\u044b\u0445 \u0441\u0442\u0440\u043e\u043a", None))
        self.ptxtInfo.setPlainText(QCoreApplication.translate("FixedBadLines", u"ptxtInfo", None))
        self.rbEditNotFixed.setText(QCoreApplication.translate("FixedBadLines", u"\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0432\u0441\u0435 \u043d\u0435 \u0438\u0441\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u043d\u044b\u0435 \u0441\u0442\u0440\u043e\u043a\u0438", None))
        self.rbEditFixed.setText(QCoreApplication.translate("FixedBadLines", u"\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0432\u0441\u0435 \u0438\u0441\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u043d\u044b\u0435 \u0441\u0442\u0440\u043e\u043a\u0438", None))
        self.rbEditSource.setText(QCoreApplication.translate("FixedBadLines", u"\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0432\u0441\u0435 \u0437\u0430\u0433\u0440\u0443\u0436\u0435\u043d\u043d\u044b\u0435 \u0431\u0438\u0442\u044b\u0435 \u0441\u0442\u0440\u043e\u043a\u0438", None))
        self.rbEditRow.setText(QCoreApplication.translate("FixedBadLines", u"\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0442\u0435\u043a\u0443\u0449\u0443\u044e \u0441\u0442\u0440\u043e\u043a\u0443", None))
        self.btnEdit.setText(QCoreApplication.translate("FixedBadLines", u"\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c", None))
        self.btnOK.setText(QCoreApplication.translate("FixedBadLines", u"OK", None))
        self.btnCancel.setText(QCoreApplication.translate("FixedBadLines", u"\u041e\u0442\u043c\u0435\u043d\u0430", None))
    # retranslateUi

