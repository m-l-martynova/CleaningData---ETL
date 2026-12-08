# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'loader.ui'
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
    QPlainTextEdit, QPushButton, QSizePolicy, QTabWidget,
    QVBoxLayout, QWidget)

class Ui_DialogLoader(object):
    def setupUi(self, DialogLoader):
        if not DialogLoader.objectName():
            DialogLoader.setObjectName(u"DialogLoader")
        DialogLoader.resize(1122, 458)
        self.verticalLayout = QVBoxLayout(DialogLoader)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.frTop = QFrame(DialogLoader)
        self.frTop.setObjectName(u"frTop")
        self.frTop.setFrameShape(QFrame.Shape.StyledPanel)
        self.frTop.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout = QHBoxLayout(self.frTop)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.frLeft = QFrame(self.frTop)
        self.frLeft.setObjectName(u"frLeft")
        self.frLeft.setFrameShape(QFrame.Shape.StyledPanel)
        self.frLeft.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_2 = QHBoxLayout(self.frLeft)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.tabData = QTabWidget(self.frLeft)
        self.tabData.setObjectName(u"tabData")
        self.tab = QWidget()
        self.tab.setObjectName(u"tab")
        self.tabData.addTab(self.tab, "")
        self.tab_2 = QWidget()
        self.tab_2.setObjectName(u"tab_2")
        self.tabData.addTab(self.tab_2, "")

        self.horizontalLayout_2.addWidget(self.tabData)


        self.horizontalLayout.addWidget(self.frLeft)

        self.frRight = QFrame(self.frTop)
        self.frRight.setObjectName(u"frRight")
        self.frRight.setMinimumSize(QSize(500, 0))
        self.frRight.setFrameShape(QFrame.Shape.StyledPanel)
        self.frRight.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_3 = QVBoxLayout(self.frRight)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.ptxtForButtonApply = QPlainTextEdit(self.frRight)
        self.ptxtForButtonApply.setObjectName(u"ptxtForButtonApply")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.ptxtForButtonApply.sizePolicy().hasHeightForWidth())
        self.ptxtForButtonApply.setSizePolicy(sizePolicy)
        self.ptxtForButtonApply.setMinimumSize(QSize(0, 200))
        self.ptxtForButtonApply.setMaximumSize(QSize(16777215, 200))
        self.ptxtForButtonApply.setStyleSheet(u"background-color: transparent; border: none;")
        self.ptxtForButtonApply.setReadOnly(True)

        self.verticalLayout_2.addWidget(self.ptxtForButtonApply)

        self.btnApply = QPushButton(self.frRight)
        self.btnApply.setObjectName(u"btnApply")

        self.verticalLayout_2.addWidget(self.btnApply)

        self.btnLoadSource = QPushButton(self.frRight)
        self.btnLoadSource.setObjectName(u"btnLoadSource")

        self.verticalLayout_2.addWidget(self.btnLoadSource)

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
        self.tab_3 = QWidget()
        self.tab_3.setObjectName(u"tab_3")
        self.verticalLayout_4 = QVBoxLayout(self.tab_3)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.tabInfo.addTab(self.tab_3, "")
        self.tab_4 = QWidget()
        self.tab_4.setObjectName(u"tab_4")
        self.tabInfo.addTab(self.tab_4, "")

        self.verticalLayout_2.addWidget(self.tabInfo)


        self.verticalLayout_3.addLayout(self.verticalLayout_2)


        self.horizontalLayout.addWidget(self.frRight)

        self.horizontalLayout.setStretch(0, 1)

        self.verticalLayout.addWidget(self.frTop)

        self.frBottom = QFrame(DialogLoader)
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
        self.frButtonsOkCancel.setFrameShape(QFrame.Shape.StyledPanel)
        self.frButtonsOkCancel.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_4 = QHBoxLayout(self.frButtonsOkCancel)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.btnOK = QPushButton(self.frButtonsOkCancel)
        self.btnOK.setObjectName(u"btnOK")
        self.btnOK.setMinimumSize(QSize(0, 24))

        self.horizontalLayout_4.addWidget(self.btnOK)

        self.btnCancel = QPushButton(self.frButtonsOkCancel)
        self.btnCancel.setObjectName(u"btnCancel")
        self.btnCancel.setMinimumSize(QSize(0, 24))

        self.horizontalLayout_4.addWidget(self.btnCancel)


        self.horizontalLayout_3.addWidget(self.frButtonsOkCancel)

        self.horizontalLayout_3.setStretch(0, 1)

        self.verticalLayout.addWidget(self.frBottom)


        self.retranslateUi(DialogLoader)

        self.tabInfo.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(DialogLoader)
    # setupUi

    def retranslateUi(self, DialogLoader):
        DialogLoader.setWindowTitle(QCoreApplication.translate("DialogLoader", u"\u041f\u0440\u0435\u0434\u0432\u0430\u0440\u0438\u0442\u0435\u043b\u044c\u043d\u044b\u0439 \u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440 (\u043f\u0435\u0440\u0432\u044b\u0435 30 \u0441\u0442\u0440\u043e\u043a)", None))
        self.tabData.setTabText(self.tabData.indexOf(self.tab), QCoreApplication.translate("DialogLoader", u"Tab 1", None))
        self.tabData.setTabText(self.tabData.indexOf(self.tab_2), QCoreApplication.translate("DialogLoader", u"Tab 2", None))
        self.ptxtForButtonApply.setPlainText(QCoreApplication.translate("DialogLoader", u"\u0415\u0441\u043b\u0438 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438 \u043a\u043e\u043b\u043e\u043d\u043e\u043a \u0442\u0435\u043a\u0443\u0449\u0435\u0433\u043e \u043b\u0438\u0441\u0442\u0430 \u043d\u0430\u0445\u043e\u0434\u044f\u0442\u0441\u044f \u043d\u0435 \u0432 \u043d\u0430\u0447\u0430\u043b\u0435 (\u043d\u0435 \u0432 \u043d\u0443\u043b\u0435\u0432\u043e\u0439 \u0441\u0442\u0440\u043e\u043a\u0435):\n"
"- \u0412\u044b\u0434\u0435\u043b\u0438\u0442\u0435 \u043d\u0430 \u043b\u0438\u0441\u0442\u0435 \u043e\u0434\u043d\u0443 \u0438\u043b\u0438 \u043d\u0435\u0441\u043a\u043e\u043b\u044c\u043a\u043e \u0441\u0442\u0440\u043e\u043a, \u0441\u043e\u043e\u0442\u0432\u0435\u0442\u0441\u0442\u0432\u0443\u044e\u0449\u0438\u0445 \u043d\u0430\u0437\u0432\u0430\u043d\u0438\u044f\u043c \u043a\u043e\u043b\u043e\u043d\u043e\u043a, \u0438 \u043d\u0430\u0436\u043c\u0438\u0442\u0435 \u043a\u043d\u043e\u043f\u043a\u0443 \u041f\u0440\u0438\u043c\u0435\u043d\u0438\u0442\u044c. \u0421\u0442\u0440\u043e\u043a\u0438 \u0434\u043e"
                        "\u043b\u0436\u043d\u044b \u0438\u0434\u0442\u0438 \u0434\u0440\u0443\u0433 \u0437\u0430 \u0434\u0440\u0443\u0433\u043e\u043c.\n"
"- \u041f\u0435\u0440\u0435\u0439\u0434\u0438\u0442\u0435 \u043d\u0430 \u0441\u043b\u0435\u0434\u0443\u044e\u0449\u0438\u0439 \u043b\u0438\u0441\u0442 \u0438 \u043f\u043e\u0432\u0442\u043e\u0440\u0438\u0442\u0435.\n"
"\n"
"\u0415\u0441\u043b\u0438 \u043d\u0430 \u043a\u0430\u043a\u043e\u043c-\u0442\u043e \u043b\u0438\u0441\u0442\u0435 \u0412\u044b \u043d\u0435 \u0443\u043a\u0430\u0436\u0435\u0442\u0435 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438 \u043a\u043e\u043b\u043e\u043d\u043e\u043a, \u0442\u043e \u043f\u0440\u0438 \u0438\u043c\u043f\u043e\u0440\u0442\u0435 \u0432 \u043a\u0430\u0447\u0435\u0441\u0442\u0432\u0435 \u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0430 \u043b\u0438\u0441\u0442\u0430 \u0431\u0443\u0434\u0435\u0442 \u043f\u0440\u0438\u043d\u044f\u0442\u0430 \u043d\u0443\u043b\u0435\u0432\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430.\n"
"\n"
"\u0414\u043b"
                        "\u044f \u0437\u0430\u0433\u0440\u0443\u0437\u043a\u0438 \u043f\u0435\u0440\u0432\u043e\u043d\u0430\u0447\u0430\u043b\u044c\u043d\u043e\u0433\u043e \u0432\u0430\u0440\u0438\u0430\u043d\u0442\u0430 \u043b\u0438\u0441\u0442\u0430 \u043d\u0430\u0436\u043c\u0438\u0442\u0435 \u043a\u043d\u043e\u043f\u043a\u0443 \u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u0438\u0441\u0445\u043e\u0434\u043d\u044b\u0439 \u0432\u0430\u0440\u0438\u0430\u043d\u0442 \u0442\u0435\u043a\u0443\u0449\u0435\u0433\u043e \u043b\u0438\u0441\u0442\u0430.", None))
        self.btnApply.setText(QCoreApplication.translate("DialogLoader", u"\u041f\u0440\u0438\u043c\u0435\u043d\u0438\u0442\u044c", None))
        self.btnLoadSource.setText(QCoreApplication.translate("DialogLoader", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u0438\u0441\u0445\u043e\u0434\u043d\u044b\u0439 \u0432\u0430\u0440\u0438\u0430\u043d\u0442 \u0442\u0435\u043a\u0443\u0449\u0435\u0433\u043e \u043b\u0438\u0441\u0442\u0430", None))
        self.tabInfo.setTabText(self.tabInfo.indexOf(self.tab_3), QCoreApplication.translate("DialogLoader", u"Tab 1", None))
        self.tabInfo.setTabText(self.tabInfo.indexOf(self.tab_4), QCoreApplication.translate("DialogLoader", u"Tab 2", None))
        self.btnOK.setText(QCoreApplication.translate("DialogLoader", u"OK", None))
        self.btnCancel.setText(QCoreApplication.translate("DialogLoader", u"\u041e\u0442\u043c\u0435\u043d\u0430", None))
    # retranslateUi

