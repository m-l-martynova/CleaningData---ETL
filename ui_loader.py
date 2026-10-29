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
from PySide6.QtWidgets import (QAbstractButton, QApplication, QDialog, QDialogButtonBox,
    QFrame, QHBoxLayout, QPlainTextEdit, QPushButton,
    QSizePolicy, QTabWidget, QVBoxLayout, QWidget)

class Ui_DialogLoader(object):
    def setupUi(self, DialogLoader):
        if not DialogLoader.objectName():
            DialogLoader.setObjectName(u"DialogLoader")
        DialogLoader.resize(1122, 458)
        self.verticalLayout = QVBoxLayout(DialogLoader)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.frame = QFrame(DialogLoader)
        self.frame.setObjectName(u"frame")
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout = QHBoxLayout(self.frame)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.frLeft = QFrame(self.frame)
        self.frLeft.setObjectName(u"frLeft")
        self.frLeft.setFrameShape(QFrame.Shape.StyledPanel)
        self.frLeft.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_2 = QHBoxLayout(self.frLeft)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.tabExcel = QTabWidget(self.frLeft)
        self.tabExcel.setObjectName(u"tabExcel")
        self.tab = QWidget()
        self.tab.setObjectName(u"tab")
        self.tabExcel.addTab(self.tab, "")
        self.tab_2 = QWidget()
        self.tab_2.setObjectName(u"tab_2")
        self.tabExcel.addTab(self.tab_2, "")

        self.horizontalLayout_2.addWidget(self.tabExcel)


        self.horizontalLayout.addWidget(self.frLeft)

        self.frRight = QFrame(self.frame)
        self.frRight.setObjectName(u"frRight")
        self.frRight.setMinimumSize(QSize(350, 0))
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
        self.ptxtForButtonApply.setMaximumSize(QSize(16777215, 60))
        self.ptxtForButtonApply.setStyleSheet(u"")
        self.ptxtForButtonApply.setReadOnly(True)

        self.verticalLayout_2.addWidget(self.ptxtForButtonApply)

        self.btnApply = QPushButton(self.frRight)
        self.btnApply.setObjectName(u"btnApply")

        self.verticalLayout_2.addWidget(self.btnApply)

        self.ptxtInfo = QPlainTextEdit(self.frRight)
        self.ptxtInfo.setObjectName(u"ptxtInfo")
        self.ptxtInfo.setStyleSheet(u"")
        self.ptxtInfo.setReadOnly(True)

        self.verticalLayout_2.addWidget(self.ptxtInfo)


        self.verticalLayout_3.addLayout(self.verticalLayout_2)


        self.horizontalLayout.addWidget(self.frRight)

        self.horizontalLayout.setStretch(0, 1)

        self.verticalLayout.addWidget(self.frame)

        self.buttonBox = QDialogButtonBox(DialogLoader)
        self.buttonBox.setObjectName(u"buttonBox")
        self.buttonBox.setOrientation(Qt.Orientation.Horizontal)
        self.buttonBox.setStandardButtons(QDialogButtonBox.StandardButton.Cancel|QDialogButtonBox.StandardButton.Ok)

        self.verticalLayout.addWidget(self.buttonBox)


        self.retranslateUi(DialogLoader)
        self.buttonBox.accepted.connect(DialogLoader.accept)
        self.buttonBox.rejected.connect(DialogLoader.reject)

        QMetaObject.connectSlotsByName(DialogLoader)
    # setupUi

    def retranslateUi(self, DialogLoader):
        DialogLoader.setWindowTitle(QCoreApplication.translate("DialogLoader", u"\u041f\u0440\u0435\u0434\u0432\u0430\u0440\u0438\u0442\u0435\u043b\u044c\u043d\u044b\u0439 \u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440 (\u043f\u0435\u0440\u0432\u044b\u0435 30 \u0441\u0442\u0440\u043e\u043a)", None))
        self.tabExcel.setTabText(self.tabExcel.indexOf(self.tab), QCoreApplication.translate("DialogLoader", u"Tab 1", None))
        self.tabExcel.setTabText(self.tabExcel.indexOf(self.tab_2), QCoreApplication.translate("DialogLoader", u"Tab 2", None))
        self.ptxtForButtonApply.setPlainText(QCoreApplication.translate("DialogLoader", u"\u0412\u044b\u0434\u0435\u043b\u0438\u0442\u0435 \u043e\u0434\u043d\u0443 \u0438\u043b\u0438 \u043d\u0435\u0441\u043a\u043e\u043b\u044c\u043a\u043e \u0441\u0442\u0440\u043e\u043a, \u0441\u043e\u043e\u0442\u0432\u0435\u0442\u0441\u0442\u0432\u0443\u044e\u0449\u0438\u0445 \u043d\u0430\u0437\u0432\u0430\u043d\u0438\u044f\u043c \u043a\u043e\u043b\u043e\u043d\u043e\u043a, \u0438 \u043d\u0430\u0436\u043c\u0438\u0442\u0435 \u041f\u0440\u0438\u043c\u0435\u043d\u0438\u0442\u044c. \u0421\u0442\u0440\u043e\u043a\u0438 \u0434\u043e\u043b\u0436\u043d\u044b \u0438\u0434\u0442\u0438 \u0434\u0440\u0443\u0433 \u0437\u0430 \u0434\u0440\u0443\u0433\u043e\u043c.", None))
        self.btnApply.setText(QCoreApplication.translate("DialogLoader", u"\u041f\u0440\u0438\u043c\u0435\u043d\u0438\u0442\u044c", None))
    # retranslateUi

