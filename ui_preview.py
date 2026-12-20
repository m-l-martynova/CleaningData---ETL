# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'preview.ui'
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
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog,
    QFrame, QHBoxLayout, QLabel, QPlainTextEdit,
    QPushButton, QSizePolicy, QTabWidget, QVBoxLayout,
    QWidget)

class Ui_DialogPreview(object):
    def setupUi(self, DialogPreview):
        if not DialogPreview.objectName():
            DialogPreview.setObjectName(u"DialogPreview")
        DialogPreview.resize(1122, 709)
        self.verticalLayout = QVBoxLayout(DialogPreview)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.frTop = QFrame(DialogPreview)
        self.frTop.setObjectName(u"frTop")
        self.frTop.setFrameShape(QFrame.Shape.StyledPanel)
        self.frTop.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout = QHBoxLayout(self.frTop)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.frLeft = QFrame(self.frTop)
        self.frLeft.setObjectName(u"frLeft")
        self.frLeft.setMinimumSize(QSize(0, 0))
        self.frLeft.setFrameShape(QFrame.Shape.StyledPanel)
        self.frLeft.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_5 = QVBoxLayout(self.frLeft)
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.verticalLayout_5.setContentsMargins(0, 0, 0, 0)
        self.frTopTabData = QFrame(self.frLeft)
        self.frTopTabData.setObjectName(u"frTopTabData")
        self.frTopTabData.setMinimumSize(QSize(0, 30))
        self.frTopTabData.setFrameShape(QFrame.Shape.StyledPanel)
        self.frTopTabData.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_2 = QHBoxLayout(self.frTopTabData)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.frButtonTab = QFrame(self.frTopTabData)
        self.frButtonTab.setObjectName(u"frButtonTab")
        self.frButtonTab.setMinimumSize(QSize(500, 0))
        self.frButtonTab.setMaximumSize(QSize(500, 16777215))
        self.frButtonTab.setFrameShape(QFrame.Shape.StyledPanel)
        self.frButtonTab.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_5 = QHBoxLayout(self.frButtonTab)
        self.horizontalLayout_5.setObjectName(u"horizontalLayout_5")
        self.cbSelectMode = QComboBox(self.frButtonTab)
        self.cbSelectMode.addItem("")
        self.cbSelectMode.addItem("")
        self.cbSelectMode.setObjectName(u"cbSelectMode")

        self.horizontalLayout_5.addWidget(self.cbSelectMode)

        self.btnInversionSelection = QPushButton(self.frButtonTab)
        self.btnInversionSelection.setObjectName(u"btnInversionSelection")
        self.btnInversionSelection.setEnabled(False)

        self.horizontalLayout_5.addWidget(self.btnInversionSelection)

        self.btnDelCols = QPushButton(self.frButtonTab)
        self.btnDelCols.setObjectName(u"btnDelCols")
        self.btnDelCols.setEnabled(False)

        self.horizontalLayout_5.addWidget(self.btnDelCols)


        self.horizontalLayout_2.addWidget(self.frButtonTab)

        self.frame_3 = QFrame(self.frTopTabData)
        self.frame_3.setObjectName(u"frame_3")
        self.frame_3.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_3.setFrameShadow(QFrame.Shadow.Raised)

        self.horizontalLayout_2.addWidget(self.frame_3)


        self.verticalLayout_5.addWidget(self.frTopTabData)

        self.frTab = QFrame(self.frLeft)
        self.frTab.setObjectName(u"frTab")
        self.frTab.setFrameShape(QFrame.Shape.StyledPanel)
        self.frTab.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_6 = QVBoxLayout(self.frTab)
        self.verticalLayout_6.setObjectName(u"verticalLayout_6")
        self.verticalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.tabData = QTabWidget(self.frTab)
        self.tabData.setObjectName(u"tabData")
        self.tab = QWidget()
        self.tab.setObjectName(u"tab")
        self.tabData.addTab(self.tab, "")

        self.verticalLayout_6.addWidget(self.tabData)


        self.verticalLayout_5.addWidget(self.frTab)


        self.horizontalLayout.addWidget(self.frLeft)

        self.frRight = QFrame(self.frTop)
        self.frRight.setObjectName(u"frRight")
        self.frRight.setMinimumSize(QSize(500, 0))
        self.frRight.setMaximumSize(QSize(500, 16777215))
        self.frRight.setFrameShape(QFrame.Shape.StyledPanel)
        self.frRight.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_3 = QVBoxLayout(self.frRight)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.label = QLabel(self.frRight)
        self.label.setObjectName(u"label")

        self.verticalLayout_2.addWidget(self.label)

        self.ptxtForButtonApply = QPlainTextEdit(self.frRight)
        self.ptxtForButtonApply.setObjectName(u"ptxtForButtonApply")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.ptxtForButtonApply.sizePolicy().hasHeightForWidth())
        self.ptxtForButtonApply.setSizePolicy(sizePolicy)
        self.ptxtForButtonApply.setMinimumSize(QSize(0, 250))
        self.ptxtForButtonApply.setMaximumSize(QSize(16777215, 350))
        self.ptxtForButtonApply.setStyleSheet(u"background-color: transparent; border: none;")
        self.ptxtForButtonApply.setReadOnly(True)

        self.verticalLayout_2.addWidget(self.ptxtForButtonApply)

        self.btnApply = QPushButton(self.frRight)
        self.btnApply.setObjectName(u"btnApply")

        self.verticalLayout_2.addWidget(self.btnApply)

        self.btnEditHeader = QPushButton(self.frRight)
        self.btnEditHeader.setObjectName(u"btnEditHeader")

        self.verticalLayout_2.addWidget(self.btnEditHeader)

        self.btnInsertHeader = QPushButton(self.frRight)
        self.btnInsertHeader.setObjectName(u"btnInsertHeader")

        self.verticalLayout_2.addWidget(self.btnInsertHeader)

        self.btnLoadSource = QPushButton(self.frRight)
        self.btnLoadSource.setObjectName(u"btnLoadSource")

        self.verticalLayout_2.addWidget(self.btnLoadSource)

        self.label_2 = QLabel(self.frRight)
        self.label_2.setObjectName(u"label_2")

        self.verticalLayout_2.addWidget(self.label_2)

        self.tabInfo = QTabWidget(self.frRight)
        self.tabInfo.setObjectName(u"tabInfo")
        self.tabInfo.setStyleSheet(u"/* \u041e\u043a\u0440\u0430\u0448\u0438\u0432\u0430\u0435\u043c \u043f\u0430\u043d\u0435\u043b\u044c \u0432 \u0446\u0432\u0435\u0442 \u043e\u043a\u043d\u0430 \u0438 \u043f\u043e\u043b\u043d\u043e\u0441\u0442\u044c\u044e \u0443\u0431\u0438\u0440\u0430\u0435\u043c \u0440\u0430\u043c\u043a\u0443 */\n"
"QTabWidget::pane { \n"
"    background-color: palette(window); \n"
"    border: none; \n"
"}\n"
"\n"
"/* \u041e\u0441\u0442\u0430\u0432\u043b\u044f\u0435\u043c \u0432\u043d\u0443\u0442\u0440\u0435\u043d\u043d\u0438\u0435 \u043a\u043e\u043d\u0442\u0435\u0439\u043d\u0435\u0440\u044b \u043f\u0440\u043e\u0437\u0440\u0430\u0447\u043d\u044b\u043c\u0438 */\n"
"QTabWidget > QWidget {\n"
"    background-color: transparent;\n"
"}\n"
"\n"
"/* \u0417\u0430\u0434\u0430\u0435\u043c \u044d\u0444\u0444\u0435\u043a\u0442 \u0443\u0433\u043b\u0443\u0431\u043b\u0435\u043d\u0438\u044f \u0434\u043b\u044f \u0441\u0430\u043c\u043e\u0439 \u043f\u0430\u043d\u0435\u043b\u0438 \u0432\u0438\u0434\u0436\u0435\u0442\u0430 */\n"
"QTabWidget::pane"
                        " {\n"
"    border: 1px solid #7a7a7a;        /* \u0422\u0435\u043c\u043d\u0430\u044f \u0432\u0435\u0440\u0445\u043d\u044f\u044f/\u043b\u0435\u0432\u0430\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 */\n"
"    border-bottom: 1px solid #ffffff; /* \u0421\u0432\u0435\u0442\u043b\u0430\u044f \u043d\u0438\u0436\u043d\u044f\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 (\u0431\u043b\u0438\u043a) */\n"
"    border-right: 1px solid #ffffff;  /* \u0421\u0432\u0435\u0442\u043b\u0430\u044f \u043f\u0440\u0430\u0432\u0430\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 (\u0431\u043b\u0438\u043a) */\n"
"    background-color: #f0f0f0;        /* \u0426\u0432\u0435\u0442 \u0444\u043e\u043d\u0430 \u0432\u043d\u0443\u0442\u0440\u0438 \u043f\u0430\u043d\u0435\u043b\u0438 */\n"
"}")
        self.tab1 = QWidget()
        self.tab1.setObjectName(u"tab1")
        self.verticalLayout_4 = QVBoxLayout(self.tab1)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.tabInfo.addTab(self.tab1, "")

        self.verticalLayout_2.addWidget(self.tabInfo)


        self.verticalLayout_3.addLayout(self.verticalLayout_2)

        self.chbHeaderInZeroRow = QCheckBox(self.frRight)
        self.chbHeaderInZeroRow.setObjectName(u"chbHeaderInZeroRow")
        self.chbHeaderInZeroRow.setEnabled(True)

        self.verticalLayout_3.addWidget(self.chbHeaderInZeroRow)

        self.chbSameStructure = QCheckBox(self.frRight)
        self.chbSameStructure.setObjectName(u"chbSameStructure")
        self.chbSameStructure.setEnabled(False)

        self.verticalLayout_3.addWidget(self.chbSameStructure)

        self.chbConcat = QCheckBox(self.frRight)
        self.chbConcat.setObjectName(u"chbConcat")
        self.chbConcat.setEnabled(False)

        self.verticalLayout_3.addWidget(self.chbConcat)

        self.chbFindRepetHeader = QCheckBox(self.frRight)
        self.chbFindRepetHeader.setObjectName(u"chbFindRepetHeader")

        self.verticalLayout_3.addWidget(self.chbFindRepetHeader)


        self.horizontalLayout.addWidget(self.frRight)

        self.horizontalLayout.setStretch(0, 1)

        self.verticalLayout.addWidget(self.frTop)

        self.frBottom = QFrame(DialogPreview)
        self.frBottom.setObjectName(u"frBottom")
        self.frBottom.setMinimumSize(QSize(0, 40))
        self.frBottom.setFrameShape(QFrame.Shape.StyledPanel)
        self.frBottom.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_3 = QHBoxLayout(self.frBottom)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.frame_2 = QFrame(self.frBottom)
        self.frame_2.setObjectName(u"frame_2")
        self.frame_2.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_2.setFrameShadow(QFrame.Shadow.Raised)

        self.horizontalLayout_3.addWidget(self.frame_2)

        self.frButtonsOkCancel = QFrame(self.frBottom)
        self.frButtonsOkCancel.setObjectName(u"frButtonsOkCancel")
        self.frButtonsOkCancel.setMinimumSize(QSize(200, 0))
        self.frButtonsOkCancel.setMaximumSize(QSize(200, 16777215))
        self.frButtonsOkCancel.setFrameShape(QFrame.Shape.StyledPanel)
        self.frButtonsOkCancel.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_4 = QHBoxLayout(self.frButtonsOkCancel)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.btnOK = QPushButton(self.frButtonsOkCancel)
        self.btnOK.setObjectName(u"btnOK")

        self.horizontalLayout_4.addWidget(self.btnOK)

        self.btnCancel = QPushButton(self.frButtonsOkCancel)
        self.btnCancel.setObjectName(u"btnCancel")

        self.horizontalLayout_4.addWidget(self.btnCancel)


        self.horizontalLayout_3.addWidget(self.frButtonsOkCancel)


        self.verticalLayout.addWidget(self.frBottom)


        self.retranslateUi(DialogPreview)

        self.tabData.setCurrentIndex(0)
        self.tabInfo.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(DialogPreview)
    # setupUi

    def retranslateUi(self, DialogPreview):
        DialogPreview.setWindowTitle(QCoreApplication.translate("DialogPreview", u"\u041f\u0440\u0435\u0434\u0432\u0430\u0440\u0438\u0442\u0435\u043b\u044c\u043d\u044b\u0439 \u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440", None))
        self.cbSelectMode.setItemText(0, QCoreApplication.translate("DialogPreview", u"\u0412\u044b\u0434\u0435\u043b\u044f\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0438", None))
        self.cbSelectMode.setItemText(1, QCoreApplication.translate("DialogPreview", u"\u0412\u044b\u0434\u0435\u043b\u044f\u0442\u044c \u043a\u043e\u043b\u043e\u043d\u043a\u0438", None))

        self.btnInversionSelection.setText(QCoreApplication.translate("DialogPreview", u"\u0418\u043d\u0432\u0435\u0440\u0441\u0438\u044f \u0432\u044b\u0434\u0435\u043b\u0435\u043d\u0438\u044f", None))
        self.btnDelCols.setText(QCoreApplication.translate("DialogPreview", u"\u0423\u0434\u0430\u043b\u0438\u0442\u044c \u043a\u043e\u043b\u043e\u043d\u043a\u0438", None))
        self.tabData.setTabText(self.tabData.indexOf(self.tab), QCoreApplication.translate("DialogPreview", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u0435 \u0434\u0430\u043d\u043d\u044b\u0435", None))
        self.label.setText(QCoreApplication.translate("DialogPreview", u"<html><head/><body><p><span style=\" font-weight:700; color:#00aa00;\">\u0423\u043a\u0430\u0436\u0438\u0442\u0435 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438 \u0442\u0430\u0431\u043b\u0438\u0446\u044b</span></p></body></html>", None))
        self.ptxtForButtonApply.setPlainText(QCoreApplication.translate("DialogPreview", u"\u0415\u0441\u043b\u0438 \u0432 \u0442\u0430\u0431\u043b\u0438\u0446\u0435 \u0435\u0441\u0442\u044c \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438:\n"
"- \u0415\u0441\u043b\u0438 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438 \u0440\u0430\u0441\u043f\u043e\u043b\u043e\u0436\u0435\u043d\u044b \u0432 \u043d\u0443\u043b\u0435\u0432\u043e\u0439 \u0441\u0442\u0440\u043e\u043a\u0435, \u0442\u043e \u0443\u0441\u0442\u0430\u043d\u043e\u0432\u0438\u0442\u0435 \u0441\u043e\u043e\u0442\u0432\u0435\u0442\u0441\u0442\u0432\u0443\u044e\u0449\u0443\u044e \u0433\u0430\u043b\u043e\u0447\u043a\u0443.\n"
"- \u0421\u043d\u0430\u0447\u0430\u043b\u0430 \u0443\u0434\u0430\u043b\u0438\u0442\u0435 \u043a\u043e\u043b\u043e\u043d\u043a\u0438 (\u0435\u0441\u043b\u0438 \u044d\u0442\u043e \u043d\u0435\u043e\u0431\u0445\u043e\u0434\u0438\u043c\u043e) \u043d\u0430 \u043e\u0434\u043d\u043e\u043c \u0438\u043b\u0438 \u043d\u0435\u0441\u043a\u043e\u043b\u044c\u043a\u0438\u0445 \u043b\u0438\u0441\u0442\u0430\u0445.\n"
"- \u0412\u044b"
                        "\u0434\u0435\u043b\u0438\u0442\u0435 \u043e\u0434\u043d\u0443 \u0438\u043b\u0438 \u043d\u0435\u0441\u043a\u043e\u043b\u044c\u043a\u043e \u0441\u0442\u0440\u043e\u043a, \u0441\u043e\u043e\u0442\u0432\u0435\u0442\u0441\u0442\u0432\u0443\u044e\u0449\u0438\u0445 \u043d\u0430\u0437\u0432\u0430\u043d\u0438\u044f\u043c \u043a\u043e\u043b\u043e\u043d\u043e\u043a, \u0438 \u043d\u0430\u0436\u043c\u0438\u0442\u0435 \u043a\u043d\u043e\u043f\u043a\u0443 \u0423\u043a\u0430\u0437\u0430\u0442\u044c \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043e\u043a. \u0421\u0442\u0440\u043e\u043a\u0438 \u0434\u043e\u043b\u0436\u043d\u044b \u0438\u0434\u0442\u0438 \u0434\u0440\u0443\u0433 \u0437\u0430 \u0434\u0440\u0443\u0433\u043e\u043c.\n"
"- \u041f\u0435\u0440\u0435\u0439\u0434\u0438\u0442\u0435 \u043d\u0430 \u0441\u043b\u0435\u0434\u0443\u044e\u0449\u0443\u044e \u0437\u0430\u043a\u043b\u0430\u0434\u043a\u0443 \u0438 \u043f\u043e\u0432\u0442\u043e\u0440\u0438\u0442\u0435 (\u0435\u0441\u043b\u0438 \u0437\u0430\u043a\u043b\u0430\u0434\u043e"
                        "\u043a \u043d\u0435\u0441\u043a\u043e\u043b\u044c\u043a\u043e).\n"
"- \u0415\u0441\u043b\u0438 \u0441\u0442\u0440\u0443\u043a\u0442\u0443\u0440\u0430 \u0434\u0430\u043d\u043d\u044b\u0445 \u043e\u0434\u0438\u043d\u0430\u043a\u043e\u0432\u0430\u044f \u043d\u0430 \u0432\u0441\u0435\u0445 \u0437\u0430\u043a\u043b\u0430\u0434\u043a\u0430\u0445, \u0442\u043e \u0443\u0441\u0442\u0430\u043d\u043e\u0432\u0438\u0442\u0435 \u0441\u043e\u043e\u0442\u0432\u0435\u0442\u0441\u0442\u0432\u0443\u0449\u0443\u044e \u0433\u0430\u043b\u043e\u0447\u043a\u0443. \u0412 \u044d\u0442\u043e\u043c \u0441\u043b\u0443\u0447\u0430\u0435 \u0443\u043a\u0430\u0437\u0430\u0442\u044c \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043e\u043a \u0434\u043e\u0441\u0442\u0430\u0442\u043e\u0447\u043d\u043e \u043d\u0430 \u043e\u0434\u043d\u043e\u043c \u043b\u0438\u0441\u0442\u0435.\n"
"- \u0421\u0444\u043e\u0440\u043c\u0438\u0440\u043e\u0432\u0430\u043d\u043d\u044b\u0439 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043e\u043a \u043c\u043e\u0436\u043d\u043e"
                        " \u043e\u0442\u0440\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c.\n"
"\n"
"\u0415\u0441\u043b\u0438 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u043e\u0432 \u043d\u0435\u0442, \u0442\u043e \u0438\u0445 \u0443\u043a\u0430\u0437\u044b\u0432\u0430\u0442\u044c \u043d\u0435 \u043d\u0443\u0436\u043d\u043e: \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438 \u0441\u0444\u043e\u0440\u043c\u0438\u0440\u0443\u044e\u0442\u0441\u044f \u043f\u043e \u043d\u043e\u043c\u0435\u0440\u0430\u043c \u0441\u0442\u043e\u043b\u0431\u0446\u043e\u0432 \u0432 \u0438\u0441\u0445\u043e\u0434\u043d\u043e\u043c \u0444\u0430\u0439\u043b\u0435 (\u0441 \u0443\u0447\u0435\u0442\u043e\u043c \u043f\u0443\u0441\u0442\u044b\u0445 \u0441\u0442\u043e\u043b\u0431\u0446\u043e\u0432) \u0438\u043b\u0438 \u043c\u043e\u0436\u043d\u043e \u0432\u0432\u0435\u0441\u0442\u0438 \u0432\u0440\u0443\u0447\u043d\u0443\u044e.", None))
        self.btnApply.setText(QCoreApplication.translate("DialogPreview", u"\u0423\u043a\u0430\u0437\u0430\u0442\u044c \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043e\u043a", None))
        self.btnEditHeader.setText(QCoreApplication.translate("DialogPreview", u"\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043e\u043a", None))
        self.btnInsertHeader.setText(QCoreApplication.translate("DialogPreview", u"\u0412\u0441\u0442\u0430\u0432\u0438\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0443 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0430", None))
        self.btnLoadSource.setText(QCoreApplication.translate("DialogPreview", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u0438\u0441\u0445\u043e\u0434\u043d\u044b\u0439 \u0432\u0430\u0440\u0438\u0430\u043d\u0442 \u0442\u0430\u0431\u043b\u0438\u0446\u044b", None))
        self.label_2.setText(QCoreApplication.translate("DialogPreview", u"<html><head/><body><p><span style=\" font-weight:700; color:#00aa00;\">\u0418\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u044f</span></p></body></html>", None))
        self.tabInfo.setTabText(self.tabInfo.indexOf(self.tab1), "")
        self.chbHeaderInZeroRow.setText(QCoreApplication.translate("DialogPreview", u"\u041d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d\u043d\u044b\u0435 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438 \u0442\u0430\u0431\u043b\u0438\u0446 \u043f\u0440\u0438\u043d\u0438\u043c\u0430\u0442\u044c \u043f\u043e \u043d\u0443\u043b\u0435\u0432\u043e\u0439 \u0441\u0442\u0440\u043e\u043a\u0435", None))
#if QT_CONFIG(tooltip)
        self.chbSameStructure.setToolTip(QCoreApplication.translate("DialogPreview", u"\u0417\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438 \u0438 \u043a\u043e\u043b\u043e\u043d\u043a\u0438 \u043f\u0440\u0438\u043d\u0438\u043c\u0430\u044e\u0442\u0441\u044f \u043f\u043e \u043b\u0438\u0441\u0442\u0443, \u043d\u0430 \u043a\u043e\u0442\u043e\u0440\u043e\u043c \u043c\u0435\u043d\u044c\u0448\u0435 \u0432\u0441\u0435\u0433\u043e \u043a\u043e\u043b\u043e\u043d\u043e\u043a", None))
#endif // QT_CONFIG(tooltip)
        self.chbSameStructure.setText(QCoreApplication.translate("DialogPreview", u"\u041e\u0434\u0438\u043d\u0430\u043a\u043e\u0432\u0430\u044f \u0441\u0442\u0440\u0443\u043a\u0442\u0443\u0440\u0430 \u0443 \u0432\u0441\u0435\u0445 \u043b\u0438\u0441\u0442\u043e\u0432", None))
        self.chbConcat.setText(QCoreApplication.translate("DialogPreview", u"\u041e\u0431\u044a\u0435\u0434\u0438\u043d\u044f\u0442\u044c \u043b\u0438\u0441\u0442\u044b", None))
        self.chbFindRepetHeader.setText(QCoreApplication.translate("DialogPreview", u"\u041f\u043e\u0441\u043b\u0435 \u0437\u0430\u0433\u0440\u0443\u0437\u043a\u0438 \u0438\u0441\u043a\u0430\u0442\u044c \u0434\u0443\u0431\u043b\u0438 \u0448\u0430\u043f\u043a\u0438 (\u0441\u0442\u0440\u043e\u043a\u0438 \u0432\u044b\u0448\u0435 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0430)", None))
        self.btnOK.setText(QCoreApplication.translate("DialogPreview", u"OK", None))
        self.btnCancel.setText(QCoreApplication.translate("DialogPreview", u"\u041e\u0442\u043c\u0435\u043d\u0430", None))
    # retranslateUi

