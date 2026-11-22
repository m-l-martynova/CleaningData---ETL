# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'edit_row.ui'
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
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QDialog, QFrame,
    QHBoxLayout, QPlainTextEdit, QPushButton, QScrollArea,
    QSizePolicy, QSplitter, QVBoxLayout, QWidget)

from custom_widgets import ListViewTextDrag

class Ui_DialogEditRow(object):
    def setupUi(self, DialogEditRow):
        if not DialogEditRow.objectName():
            DialogEditRow.setObjectName(u"DialogEditRow")
        DialogEditRow.resize(624, 526)
        self.verticalLayout = QVBoxLayout(DialogEditRow)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.frTop = QFrame(DialogEditRow)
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
        self.splitter = QSplitter(self.frTop)
        self.splitter.setObjectName(u"splitter")
        self.splitter.setOrientation(Qt.Orientation.Horizontal)
        self.frLeft = QFrame(self.splitter)
        self.frLeft.setObjectName(u"frLeft")
        self.frLeft.setFrameShape(QFrame.Shape.StyledPanel)
        self.frLeft.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_2 = QVBoxLayout(self.frLeft)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.frCaptionLeft = QFrame(self.frLeft)
        self.frCaptionLeft.setObjectName(u"frCaptionLeft")
        self.frCaptionLeft.setMinimumSize(QSize(0, 50))
        self.frCaptionLeft.setMaximumSize(QSize(16777215, 140))
        self.frCaptionLeft.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCaptionLeft.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_5 = QHBoxLayout(self.frCaptionLeft)
        self.horizontalLayout_5.setObjectName(u"horizontalLayout_5")
        self.horizontalLayout_5.setContentsMargins(0, 0, 0, 0)
        self.ptxtCaptionLeft = QPlainTextEdit(self.frCaptionLeft)
        self.ptxtCaptionLeft.setObjectName(u"ptxtCaptionLeft")
        self.ptxtCaptionLeft.setStyleSheet(u"background-color: transparent; border: none")

        self.horizontalLayout_5.addWidget(self.ptxtCaptionLeft)


        self.verticalLayout_2.addWidget(self.frCaptionLeft)

        self.frListView = QFrame(self.frLeft)
        self.frListView.setObjectName(u"frListView")
        self.frListView.setStyleSheet(u"")
        self.frListView.setFrameShape(QFrame.Shape.StyledPanel)
        self.frListView.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_4 = QHBoxLayout(self.frListView)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.horizontalLayout_4.setContentsMargins(0, 0, 0, 0)
        self.lstvSourceData = ListViewTextDrag(self.frListView)
        self.lstvSourceData.setObjectName(u"lstvSourceData")
        self.lstvSourceData.setAcceptDrops(False)
        self.lstvSourceData.setDragEnabled(True)
        self.lstvSourceData.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)

        self.horizontalLayout_4.addWidget(self.lstvSourceData)


        self.verticalLayout_2.addWidget(self.frListView)

        self.splitter.addWidget(self.frLeft)
        self.line = QFrame(self.splitter)
        self.line.setObjectName(u"line")
        self.line.setFrameShape(QFrame.Shape.VLine)
        self.line.setFrameShadow(QFrame.Shadow.Sunken)
        self.splitter.addWidget(self.line)
        self.frRight = QFrame(self.splitter)
        self.frRight.setObjectName(u"frRight")
        self.frRight.setFrameShape(QFrame.Shape.StyledPanel)
        self.frRight.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_3 = QVBoxLayout(self.frRight)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.frCaptionRight = QFrame(self.frRight)
        self.frCaptionRight.setObjectName(u"frCaptionRight")
        self.frCaptionRight.setMinimumSize(QSize(0, 20))
        self.frCaptionRight.setMaximumSize(QSize(16777215, 50))
        self.frCaptionRight.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCaptionRight.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_6 = QHBoxLayout(self.frCaptionRight)
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.horizontalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.ptxtCaptionRight = QPlainTextEdit(self.frCaptionRight)
        self.ptxtCaptionRight.setObjectName(u"ptxtCaptionRight")
        self.ptxtCaptionRight.setStyleSheet(u"background-color: transparent; border: none")

        self.horizontalLayout_6.addWidget(self.ptxtCaptionRight)


        self.verticalLayout_3.addWidget(self.frCaptionRight)

        self.scrollArea = QScrollArea(self.frRight)
        self.scrollArea.setObjectName(u"scrollArea")
        self.scrollArea.setWidgetResizable(True)
        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName(u"scrollAreaWidgetContents")
        self.scrollAreaWidgetContents.setGeometry(QRect(0, 0, 291, 394))
        self.verticalLayout_5 = QVBoxLayout(self.scrollAreaWidgetContents)
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.LayoutRight = QVBoxLayout()
        self.LayoutRight.setObjectName(u"LayoutRight")

        self.verticalLayout_5.addLayout(self.LayoutRight)

        self.scrollArea.setWidget(self.scrollAreaWidgetContents)

        self.verticalLayout_3.addWidget(self.scrollArea)

        self.splitter.addWidget(self.frRight)

        self.horizontalLayout.addWidget(self.splitter)


        self.verticalLayout.addWidget(self.frTop)

        self.frBottom = QFrame(DialogEditRow)
        self.frBottom.setObjectName(u"frBottom")
        self.frBottom.setMinimumSize(QSize(0, 40))
        self.frBottom.setFrameShape(QFrame.Shape.StyledPanel)
        self.frBottom.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_2 = QHBoxLayout(self.frBottom)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.frButtonLoad = QFrame(self.frBottom)
        self.frButtonLoad.setObjectName(u"frButtonLoad")
        self.frButtonLoad.setFrameShape(QFrame.Shape.StyledPanel)
        self.frButtonLoad.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_7 = QHBoxLayout(self.frButtonLoad)
        self.horizontalLayout_7.setObjectName(u"horizontalLayout_7")
        self.horizontalLayout_7.setContentsMargins(0, 0, 0, 0)
        self.frame_3 = QFrame(self.frButtonLoad)
        self.frame_3.setObjectName(u"frame_3")
        self.frame_3.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_3.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_8 = QHBoxLayout(self.frame_3)
        self.horizontalLayout_8.setObjectName(u"horizontalLayout_8")
        self.horizontalLayout_8.setContentsMargins(0, 0, 0, 0)
        self.btnLoadAll = QPushButton(self.frame_3)
        self.btnLoadAll.setObjectName(u"btnLoadAll")
        self.btnLoadAll.setMinimumSize(QSize(150, 0))
        self.btnLoadAll.setMaximumSize(QSize(150, 16777215))

        self.horizontalLayout_8.addWidget(self.btnLoadAll)


        self.horizontalLayout_7.addWidget(self.frame_3)

        self.frame_2 = QFrame(self.frButtonLoad)
        self.frame_2.setObjectName(u"frame_2")
        self.frame_2.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_2.setFrameShadow(QFrame.Shadow.Raised)

        self.horizontalLayout_7.addWidget(self.frame_2)


        self.horizontalLayout_2.addWidget(self.frButtonLoad)

        self.frOkCancel = QFrame(self.frBottom)
        self.frOkCancel.setObjectName(u"frOkCancel")
        self.frOkCancel.setFrameShape(QFrame.Shape.StyledPanel)
        self.frOkCancel.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_3 = QHBoxLayout(self.frOkCancel)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.btnOK = QPushButton(self.frOkCancel)
        self.btnOK.setObjectName(u"btnOK")

        self.horizontalLayout_3.addWidget(self.btnOK)

        self.btnCancel = QPushButton(self.frOkCancel)
        self.btnCancel.setObjectName(u"btnCancel")

        self.horizontalLayout_3.addWidget(self.btnCancel)


        self.horizontalLayout_2.addWidget(self.frOkCancel)

        self.horizontalLayout_2.setStretch(0, 1)

        self.verticalLayout.addWidget(self.frBottom)

        self.verticalLayout.setStretch(0, 1)

        self.retranslateUi(DialogEditRow)

        QMetaObject.connectSlotsByName(DialogEditRow)
    # setupUi

    def retranslateUi(self, DialogEditRow):
        DialogEditRow.setWindowTitle(QCoreApplication.translate("DialogEditRow", u"\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435 \u0441\u0442\u0440\u043e\u043a\u0438", None))
        self.ptxtCaptionLeft.setPlainText(QCoreApplication.translate("DialogEditRow", u"\u0412 \u0441\u043f\u0438\u0441\u043a\u0435 \u043f\u0440\u0438\u0432\u0435\u0434\u0435\u043d\u044b \u0437\u043d\u0430\u0447\u0435\u043d\u0438\u044f \u0438\u0437 \u044f\u0447\u0435\u0435\u043a \u0441\u0442\u0440\u043e\u043a\u0438. \u0412\u044b\u0434\u0435\u043b\u0438\u0442\u0435 \u0441\u0442\u0440\u043e\u043a\u0443 \u0438 \u043f\u0435\u0440\u0435\u0442\u0430\u0449\u0438\u0442\u0435 \u043d\u0430 \u043f\u043e\u043b\u0435 \u0441\u043f\u0440\u0430\u0432\u0430, \u0441\u043e\u043e\u0442\u0432\u0435\u0442\u0441\u0442\u0432\u0443\u044e\u0449\u0435\u0435 \u043d\u0443\u0436\u043d\u043e\u0439 \u043a\u043e\u043b\u043e\u043d\u043a\u0435. \u041f\u043e \u0443\u043c\u043e\u043b\u0447\u0430\u043d\u0438\u044e \u043e\u0442\u043e\u0431\u0440\u0430\u0436\u0430\u044e\u0442\u0441\u044f \u0442\u043e\u043b\u044c\u043a\u043e \u0442\u0435 \u0437\u043d\u0430\u0447\u0435\u043d\u0438\u044f, \u043a\u043e\u0442\u043e\u0440\u044b\u0435 \u0440\u0430\u0441\u043f\u043e\u043b\u043e\u0436\u0435\u043d\u044b \u0432 \u0441\u0442\u043e\u043b\u0431\u0446"
                        "\u0430\u0445 \u0431\u0435\u0437 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0430. \u0415\u0441\u043b\u0438 \u043d\u0435\u043e\u0431\u0445\u043e\u0434\u0438\u043c\u043e \u0437\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u0435 \u0432\u0441\u0435 \u0437\u043d\u0430\u0447\u0435\u043d\u0438\u044f \u0438\u0437 \u044f\u0447\u0435\u0435\u043a \u0441\u0442\u0440\u043e\u043a\u0438, \u043d\u0430\u0436\u0430\u0432 \u0441\u043e\u043e\u0442\u0432\u0435\u0442\u0441\u0442\u0432\u0443\u0449\u0443\u044e \u043a\u043d\u043e\u043f\u043a\u0443.", None))
        self.ptxtCaptionRight.setPlainText(QCoreApplication.translate("DialogEditRow", u"\u041e\u0442\u0440\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u0443\u0439\u0442\u0435 \u0437\u043d\u0430\u0447\u0435\u043d\u0438\u044f, \u0435\u0441\u043b\u0438 \u044d\u0442\u043e \u043d\u0435\u043e\u0431\u0445\u043e\u0434\u0438\u043c\u043e.", None))
        self.btnLoadAll.setText(QCoreApplication.translate("DialogEditRow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u0432\u0441\u0435 \u0437\u043d\u0430\u0447\u0435\u043d\u0438\u044f", None))
        self.btnOK.setText(QCoreApplication.translate("DialogEditRow", u"OK", None))
        self.btnCancel.setText(QCoreApplication.translate("DialogEditRow", u"\u041e\u0442\u043c\u0435\u043d\u0430", None))
    # retranslateUi

