# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'settings.ui'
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
    QFormLayout, QFrame, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QSizePolicy, QTabWidget,
    QVBoxLayout, QWidget)

class Ui_DialogSettings(object):
    def setupUi(self, DialogSettings):
        if not DialogSettings.objectName():
            DialogSettings.setObjectName(u"DialogSettings")
        DialogSettings.resize(408, 458)
        self.verticalLayout = QVBoxLayout(DialogSettings)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.frTop = QFrame(DialogSettings)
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
        self.verticalLayout_2 = QVBoxLayout(self.frTop)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(6, 0, 6, 0)
        self.tabData = QTabWidget(self.frTop)
        self.tabData.setObjectName(u"tabData")
        self.sheetParsing = QWidget()
        self.sheetParsing.setObjectName(u"sheetParsing")
        self.verticalLayout_3 = QVBoxLayout(self.sheetParsing)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(6, 0, 6, 0)
        self.frEngineDefault = QFrame(self.sheetParsing)
        self.frEngineDefault.setObjectName(u"frEngineDefault")
        self.frEngineDefault.setFrameShape(QFrame.Shape.StyledPanel)
        self.frEngineDefault.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_6 = QHBoxLayout(self.frEngineDefault)
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.horizontalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.chbEngineDefault = QCheckBox(self.frEngineDefault)
        self.chbEngineDefault.setObjectName(u"chbEngineDefault")
        self.chbEngineDefault.setChecked(True)

        self.horizontalLayout_6.addWidget(self.chbEngineDefault)


        self.verticalLayout_3.addWidget(self.frEngineDefault)

        self.frEngine = QFrame(self.sheetParsing)
        self.frEngine.setObjectName(u"frEngine")
        self.frEngine.setFrameShape(QFrame.Shape.StyledPanel)
        self.frEngine.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout = QHBoxLayout(self.frEngine)
        self.horizontalLayout.setSpacing(6)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.formLayout = QFormLayout()
        self.formLayout.setObjectName(u"formLayout")
        self.label = QLabel(self.frEngine)
        self.label.setObjectName(u"label")

        self.formLayout.setWidget(0, QFormLayout.ItemRole.LabelRole, self.label)

        self.cbEngineXlsx = QComboBox(self.frEngine)
        self.cbEngineXlsx.setObjectName(u"cbEngineXlsx")
        self.cbEngineXlsx.setEnabled(False)
        self.cbEngineXlsx.setMinimumSize(QSize(50, 0))
        self.cbEngineXlsx.setMaximumSize(QSize(120, 16777215))

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.cbEngineXlsx)

        self.label_2 = QLabel(self.frEngine)
        self.label_2.setObjectName(u"label_2")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.label_2)

        self.cbEngineXls = QComboBox(self.frEngine)
        self.cbEngineXls.setObjectName(u"cbEngineXls")
        self.cbEngineXls.setEnabled(False)
        self.cbEngineXls.setMinimumSize(QSize(50, 0))
        self.cbEngineXls.setMaximumSize(QSize(120, 16777215))

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.cbEngineXls)

        self.label_3 = QLabel(self.frEngine)
        self.label_3.setObjectName(u"label_3")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.label_3)

        self.cbEngineXlsb = QComboBox(self.frEngine)
        self.cbEngineXlsb.setObjectName(u"cbEngineXlsb")
        self.cbEngineXlsb.setEnabled(False)
        self.cbEngineXlsb.setMinimumSize(QSize(50, 0))
        self.cbEngineXlsb.setMaximumSize(QSize(120, 16777215))

        self.formLayout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.cbEngineXlsb)

        self.label_4 = QLabel(self.frEngine)
        self.label_4.setObjectName(u"label_4")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.label_4)

        self.cbEngineXlsm = QComboBox(self.frEngine)
        self.cbEngineXlsm.setObjectName(u"cbEngineXlsm")
        self.cbEngineXlsm.setEnabled(False)
        self.cbEngineXlsm.setMinimumSize(QSize(50, 0))
        self.cbEngineXlsm.setMaximumSize(QSize(120, 16777215))

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.cbEngineXlsm)

        self.label_5 = QLabel(self.frEngine)
        self.label_5.setObjectName(u"label_5")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.LabelRole, self.label_5)

        self.cbEngineCsv = QComboBox(self.frEngine)
        self.cbEngineCsv.setObjectName(u"cbEngineCsv")
        self.cbEngineCsv.setEnabled(False)
        self.cbEngineCsv.setMinimumSize(QSize(50, 0))
        self.cbEngineCsv.setMaximumSize(QSize(120, 16777215))

        self.formLayout.setWidget(4, QFormLayout.ItemRole.FieldRole, self.cbEngineCsv)

        self.label_6 = QLabel(self.frEngine)
        self.label_6.setObjectName(u"label_6")

        self.formLayout.setWidget(5, QFormLayout.ItemRole.LabelRole, self.label_6)

        self.cbEngineOds = QComboBox(self.frEngine)
        self.cbEngineOds.setObjectName(u"cbEngineOds")
        self.cbEngineOds.setEnabled(False)
        self.cbEngineOds.setMinimumSize(QSize(50, 0))
        self.cbEngineOds.setMaximumSize(QSize(120, 16777215))

        self.formLayout.setWidget(5, QFormLayout.ItemRole.FieldRole, self.cbEngineOds)

        self.label_7 = QLabel(self.frEngine)
        self.label_7.setObjectName(u"label_7")

        self.formLayout.setWidget(6, QFormLayout.ItemRole.LabelRole, self.label_7)

        self.leCountRowPreview = QLineEdit(self.frEngine)
        self.leCountRowPreview.setObjectName(u"leCountRowPreview")
        self.leCountRowPreview.setMinimumSize(QSize(50, 0))
        self.leCountRowPreview.setMaximumSize(QSize(120, 16777215))

        self.formLayout.setWidget(6, QFormLayout.ItemRole.FieldRole, self.leCountRowPreview)

        self.label_8 = QLabel(self.frEngine)
        self.label_8.setObjectName(u"label_8")

        self.formLayout.setWidget(7, QFormLayout.ItemRole.LabelRole, self.label_8)

        self.leCountRow = QLineEdit(self.frEngine)
        self.leCountRow.setObjectName(u"leCountRow")
        self.leCountRow.setEnabled(False)
        self.leCountRow.setMinimumSize(QSize(50, 0))
        self.leCountRow.setMaximumSize(QSize(120, 16777215))

        self.formLayout.setWidget(7, QFormLayout.ItemRole.FieldRole, self.leCountRow)


        self.horizontalLayout.addLayout(self.formLayout)


        self.verticalLayout_3.addWidget(self.frEngine)

        self.frCheckBoxOnly = QFrame(self.sheetParsing)
        self.frCheckBoxOnly.setObjectName(u"frCheckBoxOnly")
        self.frCheckBoxOnly.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCheckBoxOnly.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_4 = QVBoxLayout(self.frCheckBoxOnly)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.verticalLayout_4.setContentsMargins(0, 0, 0, 0)
        self.chbPreviewLoadRawAll = QCheckBox(self.frCheckBoxOnly)
        self.chbPreviewLoadRawAll.setObjectName(u"chbPreviewLoadRawAll")

        self.verticalLayout_4.addWidget(self.chbPreviewLoadRawAll)

        self.chbLoadRawAll = QCheckBox(self.frCheckBoxOnly)
        self.chbLoadRawAll.setObjectName(u"chbLoadRawAll")
        self.chbLoadRawAll.setChecked(True)

        self.verticalLayout_4.addWidget(self.chbLoadRawAll)

        self.chbSearchDimension = QCheckBox(self.frCheckBoxOnly)
        self.chbSearchDimension.setObjectName(u"chbSearchDimension")
        self.chbSearchDimension.setChecked(True)

        self.verticalLayout_4.addWidget(self.chbSearchDimension)


        self.verticalLayout_3.addWidget(self.frCheckBoxOnly)

        self.frBigFile = QFrame(self.sheetParsing)
        self.frBigFile.setObjectName(u"frBigFile")
        self.frBigFile.setFrameShape(QFrame.Shape.StyledPanel)
        self.frBigFile.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_4 = QHBoxLayout(self.frBigFile)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.horizontalLayout_4.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout_5 = QHBoxLayout()
        self.horizontalLayout_5.setObjectName(u"horizontalLayout_5")
        self.horizontalLayout_5.setContentsMargins(-1, -1, 12, -1)
        self.label_9 = QLabel(self.frBigFile)
        self.label_9.setObjectName(u"label_9")

        self.horizontalLayout_5.addWidget(self.label_9)

        self.leBigFileSize = QLineEdit(self.frBigFile)
        self.leBigFileSize.setObjectName(u"leBigFileSize")
        self.leBigFileSize.setMinimumSize(QSize(50, 0))
        self.leBigFileSize.setMaximumSize(QSize(120, 16777215))

        self.horizontalLayout_5.addWidget(self.leBigFileSize)


        self.horizontalLayout_4.addLayout(self.horizontalLayout_5)


        self.verticalLayout_3.addWidget(self.frBigFile)

        self.tabData.addTab(self.sheetParsing, "")
        self.sheetCommon = QWidget()
        self.sheetCommon.setObjectName(u"sheetCommon")
        self.tabData.addTab(self.sheetCommon, "")

        self.verticalLayout_2.addWidget(self.tabData)


        self.verticalLayout.addWidget(self.frTop)

        self.frBottom = QFrame(DialogSettings)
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

        self.frame_2 = QFrame(self.frBottom)
        self.frame_2.setObjectName(u"frame_2")
        self.frame_2.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_2.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_3 = QHBoxLayout(self.frame_2)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.btnOK = QPushButton(self.frame_2)
        self.btnOK.setObjectName(u"btnOK")

        self.horizontalLayout_3.addWidget(self.btnOK)

        self.btnCancel = QPushButton(self.frame_2)
        self.btnCancel.setObjectName(u"btnCancel")

        self.horizontalLayout_3.addWidget(self.btnCancel)


        self.horizontalLayout_2.addWidget(self.frame_2)

        self.horizontalLayout_2.setStretch(0, 1)

        self.verticalLayout.addWidget(self.frBottom)

        self.verticalLayout.setStretch(0, 1)

        self.retranslateUi(DialogSettings)

        self.tabData.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(DialogSettings)
    # setupUi

    def retranslateUi(self, DialogSettings):
        DialogSettings.setWindowTitle(QCoreApplication.translate("DialogSettings", u"\u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0438", None))
        self.chbEngineDefault.setText(QCoreApplication.translate("DialogSettings", u"\u041f\u0440\u0438\u043d\u0438\u043c\u0430\u0442\u044c \u0434\u0432\u0438\u0436\u043a\u0438 \u043f\u043e \u0443\u043c\u043e\u043b\u0447\u0430\u043d\u0438\u044e", None))
        self.label.setText(QCoreApplication.translate("DialogSettings", u"\u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 Excel \u0441 \u0440\u0430\u0441\u0448\u0438\u0440\u0435\u043d\u0438\u0435\u043c .xlsx", None))
        self.label_2.setText(QCoreApplication.translate("DialogSettings", u"\u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 Excel \u0441 \u0440\u0430\u0441\u0448\u0438\u0440\u0435\u043d\u0438\u0435\u043c .xls", None))
        self.label_3.setText(QCoreApplication.translate("DialogSettings", u"\u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 Excel \u0441 \u0440\u0430\u0441\u0448\u0438\u0440\u0435\u043d\u0438\u0435\u043c .xlsb", None))
        self.label_4.setText(QCoreApplication.translate("DialogSettings", u"\u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 Excel \u0441 \u0440\u0430\u0441\u0448\u0438\u0440\u0435\u043d\u0438\u0435\u043c .xlsm", None))
        self.label_5.setText(QCoreApplication.translate("DialogSettings", u"\u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 CSV (.csv)", None))
        self.label_6.setText(QCoreApplication.translate("DialogSettings", u"\u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 OpenDocument (.ods)", None))
        self.label_7.setText(QCoreApplication.translate("DialogSettings", u"\u041a\u043e\u043b\u0438\u0447\u0435\u0441\u0442\u0432\u043e \u0441\u0442\u0440\u043e\u043a \u0432 \u0440\u0435\u0436\u0438\u043c\u0435 \u043f\u0440\u0435\u0434\u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440\u0430", None))
        self.leCountRowPreview.setText(QCoreApplication.translate("DialogSettings", u"30", None))
        self.label_8.setText(QCoreApplication.translate("DialogSettings", u"\u041a\u043e\u043b\u0438\u0447\u0435\u0441\u0442\u0432\u043e \u0441\u0442\u0440\u043e\u043a \u0432 \u0433\u043b\u0430\u0432\u043d\u043e\u043c \u043e\u043a\u043d\u0435", None))
        self.chbPreviewLoadRawAll.setText(QCoreApplication.translate("DialogSettings", u"\u0417\u0430\u0433\u0440\u0443\u0436\u0430\u0442\u044c \u0432\u0441\u0435 \u0441\u0442\u0440\u043e\u043a\u0438 \u0432 \u0440\u0435\u0436\u0438\u043c\u0435 \u043f\u0440\u0435\u0434\u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440\u0430", None))
        self.chbLoadRawAll.setText(QCoreApplication.translate("DialogSettings", u"\u0417\u0430\u0433\u0440\u0443\u0436\u0430\u0442\u044c \u0432\u0441\u0435 \u0441\u0442\u0440\u043e\u043a\u0438 \u0432 \u0433\u043b\u0430\u0432\u043d\u043e\u043c \u043e\u043a\u043d\u0435", None))
        self.chbSearchDimension.setText(QCoreApplication.translate("DialogSettings", u"\u041d\u0435 \u043e\u043f\u0440\u0435\u0434\u0435\u043b\u044f\u0442\u044c \u0440\u0430\u0437\u043c\u0435\u0440\u043d\u043e\u0441\u0442\u044c \u0432 \u043f\u0440\u0435\u0434\u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440\u0435 \u0434\u043b\u044f \u0431\u043e\u043b\u044c\u0448\u0438\u0445 \u0444\u0430\u0439\u043b\u043e\u0432", None))
        self.label_9.setText(QCoreApplication.translate("DialogSettings", u"\u0420\u0430\u0437\u043c\u0435\u0440 \u0431\u043e\u043b\u044c\u0448\u0438\u0445 \u0444\u0430\u0439\u043b\u043e\u0432 (\u041c\u0411)", None))
        self.leBigFileSize.setText(QCoreApplication.translate("DialogSettings", u"15", None))
        self.tabData.setTabText(self.tabData.indexOf(self.sheetParsing), QCoreApplication.translate("DialogSettings", u"\u0427\u0442\u0435\u043d\u0438\u0435 \u0444\u0430\u0439\u043b\u043e\u0432", None))
        self.tabData.setTabText(self.tabData.indexOf(self.sheetCommon), QCoreApplication.translate("DialogSettings", u"\u041e\u0431\u0449\u0438\u0435", None))
        self.btnOK.setText(QCoreApplication.translate("DialogSettings", u"OK", None))
        self.btnCancel.setText(QCoreApplication.translate("DialogSettings", u"\u041e\u0442\u043c\u0435\u043d\u0430", None))
    # retranslateUi

