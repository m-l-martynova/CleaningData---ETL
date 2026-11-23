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
    QLineEdit, QPushButton, QSizePolicy, QSpinBox,
    QTabWidget, QVBoxLayout, QWidget)

class Ui_DialogSettings(object):
    def setupUi(self, DialogSettings):
        if not DialogSettings.objectName():
            DialogSettings.setObjectName(u"DialogSettings")
        DialogSettings.resize(442, 510)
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
        self.frEngineDefault = QFrame(self.sheetParsing)
        self.frEngineDefault.setObjectName(u"frEngineDefault")
        self.frEngineDefault.setFrameShape(QFrame.Shape.StyledPanel)
        self.frEngineDefault.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_6 = QHBoxLayout(self.frEngineDefault)
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.horizontalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.use_engines_default = QCheckBox(self.frEngineDefault)
        self.use_engines_default.setObjectName(u"use_engines_default")
        self.use_engines_default.setChecked(True)

        self.horizontalLayout_6.addWidget(self.use_engines_default)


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

        self.xlsx_engine = QComboBox(self.frEngine)
        self.xlsx_engine.setObjectName(u"xlsx_engine")
        self.xlsx_engine.setEnabled(False)
        self.xlsx_engine.setMinimumSize(QSize(120, 0))
        self.xlsx_engine.setMaximumSize(QSize(16777215, 16777215))

        self.formLayout.setWidget(0, QFormLayout.ItemRole.FieldRole, self.xlsx_engine)

        self.label_2 = QLabel(self.frEngine)
        self.label_2.setObjectName(u"label_2")

        self.formLayout.setWidget(1, QFormLayout.ItemRole.LabelRole, self.label_2)

        self.xls_engine = QComboBox(self.frEngine)
        self.xls_engine.setObjectName(u"xls_engine")
        self.xls_engine.setEnabled(False)
        self.xls_engine.setMinimumSize(QSize(120, 0))
        self.xls_engine.setMaximumSize(QSize(16777215, 16777215))

        self.formLayout.setWidget(1, QFormLayout.ItemRole.FieldRole, self.xls_engine)

        self.label_3 = QLabel(self.frEngine)
        self.label_3.setObjectName(u"label_3")

        self.formLayout.setWidget(2, QFormLayout.ItemRole.LabelRole, self.label_3)

        self.xlsb_engine = QComboBox(self.frEngine)
        self.xlsb_engine.setObjectName(u"xlsb_engine")
        self.xlsb_engine.setEnabled(False)
        self.xlsb_engine.setMinimumSize(QSize(120, 0))
        self.xlsb_engine.setMaximumSize(QSize(16777215, 16777215))

        self.formLayout.setWidget(2, QFormLayout.ItemRole.FieldRole, self.xlsb_engine)

        self.label_4 = QLabel(self.frEngine)
        self.label_4.setObjectName(u"label_4")

        self.formLayout.setWidget(3, QFormLayout.ItemRole.LabelRole, self.label_4)

        self.xlsm_engine = QComboBox(self.frEngine)
        self.xlsm_engine.setObjectName(u"xlsm_engine")
        self.xlsm_engine.setEnabled(False)
        self.xlsm_engine.setMinimumSize(QSize(120, 0))
        self.xlsm_engine.setMaximumSize(QSize(16777215, 16777215))

        self.formLayout.setWidget(3, QFormLayout.ItemRole.FieldRole, self.xlsm_engine)

        self.label_5 = QLabel(self.frEngine)
        self.label_5.setObjectName(u"label_5")

        self.formLayout.setWidget(4, QFormLayout.ItemRole.LabelRole, self.label_5)

        self.csv_engine = QComboBox(self.frEngine)
        self.csv_engine.setObjectName(u"csv_engine")
        self.csv_engine.setEnabled(False)
        self.csv_engine.setMinimumSize(QSize(120, 0))
        self.csv_engine.setMaximumSize(QSize(16777215, 16777215))

        self.formLayout.setWidget(4, QFormLayout.ItemRole.FieldRole, self.csv_engine)

        self.label_6 = QLabel(self.frEngine)
        self.label_6.setObjectName(u"label_6")

        self.formLayout.setWidget(5, QFormLayout.ItemRole.LabelRole, self.label_6)

        self.ods_engine = QComboBox(self.frEngine)
        self.ods_engine.setObjectName(u"ods_engine")
        self.ods_engine.setEnabled(False)
        self.ods_engine.setMinimumSize(QSize(120, 0))
        self.ods_engine.setMaximumSize(QSize(16777215, 16777215))

        self.formLayout.setWidget(5, QFormLayout.ItemRole.FieldRole, self.ods_engine)

        self.label_7 = QLabel(self.frEngine)
        self.label_7.setObjectName(u"label_7")

        self.formLayout.setWidget(6, QFormLayout.ItemRole.LabelRole, self.label_7)

        self.count_rows_preview = QLineEdit(self.frEngine)
        self.count_rows_preview.setObjectName(u"count_rows_preview")
        self.count_rows_preview.setMinimumSize(QSize(120, 0))

        self.formLayout.setWidget(6, QFormLayout.ItemRole.FieldRole, self.count_rows_preview)

        self.label_8 = QLabel(self.frEngine)
        self.label_8.setObjectName(u"label_8")

        self.formLayout.setWidget(7, QFormLayout.ItemRole.LabelRole, self.label_8)

        self.count_rows = QLineEdit(self.frEngine)
        self.count_rows.setObjectName(u"count_rows")
        self.count_rows.setEnabled(False)

        self.formLayout.setWidget(7, QFormLayout.ItemRole.FieldRole, self.count_rows)


        self.horizontalLayout.addLayout(self.formLayout)


        self.verticalLayout_3.addWidget(self.frEngine)

        self.frCheckBoxOnly = QFrame(self.sheetParsing)
        self.frCheckBoxOnly.setObjectName(u"frCheckBoxOnly")
        self.frCheckBoxOnly.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCheckBoxOnly.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_4 = QVBoxLayout(self.frCheckBoxOnly)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.verticalLayout_4.setContentsMargins(0, 0, 0, 0)
        self.chb_count_rows_preview = QCheckBox(self.frCheckBoxOnly)
        self.chb_count_rows_preview.setObjectName(u"chb_count_rows_preview")

        self.verticalLayout_4.addWidget(self.chb_count_rows_preview)

        self.chb_count_rows = QCheckBox(self.frCheckBoxOnly)
        self.chb_count_rows.setObjectName(u"chb_count_rows")
        self.chb_count_rows.setChecked(True)

        self.verticalLayout_4.addWidget(self.chb_count_rows)

        self.search_dimension = QCheckBox(self.frCheckBoxOnly)
        self.search_dimension.setObjectName(u"search_dimension")
        self.search_dimension.setChecked(True)

        self.verticalLayout_4.addWidget(self.search_dimension)

        self.dtype = QCheckBox(self.frCheckBoxOnly)
        self.dtype.setObjectName(u"dtype")

        self.verticalLayout_4.addWidget(self.dtype)


        self.verticalLayout_3.addWidget(self.frCheckBoxOnly)

        self.csv_unescape = QCheckBox(self.sheetParsing)
        self.csv_unescape.setObjectName(u"csv_unescape")

        self.verticalLayout_3.addWidget(self.csv_unescape)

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

        self.big_file_size = QSpinBox(self.frBigFile)
        self.big_file_size.setObjectName(u"big_file_size")
        self.big_file_size.setMinimumSize(QSize(120, 0))
        self.big_file_size.setMaximumSize(QSize(120, 16777215))

        self.horizontalLayout_5.addWidget(self.big_file_size)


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
        self.use_engines_default.setText(QCoreApplication.translate("DialogSettings", u"\u0418\u0441\u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u044c \u0434\u0432\u0438\u0436\u043a\u0438 \u043f\u043e \u0443\u043c\u043e\u043b\u0447\u0430\u043d\u0438\u044e", None))
        self.label.setText(QCoreApplication.translate("DialogSettings", u"    \u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 Excel \u0441 \u0440\u0430\u0441\u0448\u0438\u0440\u0435\u043d\u0438\u0435\u043c .xlsx", None))
        self.label_2.setText(QCoreApplication.translate("DialogSettings", u"    \u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 Excel \u0441 \u0440\u0430\u0441\u0448\u0438\u0440\u0435\u043d\u0438\u0435\u043c .xls", None))
        self.label_3.setText(QCoreApplication.translate("DialogSettings", u"    \u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 Excel \u0441 \u0440\u0430\u0441\u0448\u0438\u0440\u0435\u043d\u0438\u0435\u043c .xlsb", None))
        self.label_4.setText(QCoreApplication.translate("DialogSettings", u"    \u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 Excel \u0441 \u0440\u0430\u0441\u0448\u0438\u0440\u0435\u043d\u0438\u0435\u043c .xlsm", None))
        self.label_5.setText(QCoreApplication.translate("DialogSettings", u"    \u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 CSV (.csv)", None))
        self.label_6.setText(QCoreApplication.translate("DialogSettings", u"    \u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 OpenDocument (.ods)", None))
        self.label_7.setText(QCoreApplication.translate("DialogSettings", u"\u041a\u043e\u043b\u0438\u0447\u0435\u0441\u0442\u0432\u043e \u0441\u0442\u0440\u043e\u043a \u0434\u043b\u044f \u0440\u0435\u0436\u0438\u043c\u0430 \u043f\u0440\u0435\u0434\u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440\u0430", None))
        self.label_8.setText(QCoreApplication.translate("DialogSettings", u"\u041a\u043e\u043b\u0438\u0447\u0435\u0441\u0442\u0432\u043e \u0441\u0442\u0440\u043e\u043a \u0434\u043b\u044f \u0433\u043b\u0430\u0432\u043d\u043e\u0433\u043e \u043e\u043a\u043d\u0430", None))
        self.chb_count_rows_preview.setText(QCoreApplication.translate("DialogSettings", u"\u0417\u0430\u0433\u0440\u0443\u0436\u0430\u0442\u044c \u0432\u0441\u0435 \u0441\u0442\u0440\u043e\u043a\u0438 \u0432 \u0440\u0435\u0436\u0438\u043c\u0435 \u043f\u0440\u0435\u0434\u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440\u0430", None))
        self.chb_count_rows.setText(QCoreApplication.translate("DialogSettings", u"\u0417\u0430\u0433\u0440\u0443\u0436\u0430\u0442\u044c \u0432\u0441\u0435 \u0441\u0442\u0440\u043e\u043a\u0438 \u0432 \u0433\u043b\u0430\u0432\u043d\u043e\u043c \u043e\u043a\u043d\u0435", None))
        self.search_dimension.setText(QCoreApplication.translate("DialogSettings", u"\u041e\u043f\u0440\u0435\u0434\u0435\u043b\u044f\u0442\u044c \u0440\u0430\u0437\u043c\u0435\u0440\u043d\u043e\u0441\u0442\u044c \u0432 \u043f\u0440\u0435\u0434\u043f\u0440\u043e\u0441\u043c\u043e\u0442\u0440\u0435", None))
        self.dtype.setText(QCoreApplication.translate("DialogSettings", u"\u0427\u0438\u0442\u0430\u0442\u044c \u043a\u0430\u043a \u0442\u0435\u043a\u0441\u0442 Excel \u0444\u0430\u0439\u043b\u044b (\u0441\u043e\u0445\u0440\u0430\u043d\u044f\u0442\u044c \u0432\u0435\u0434\u0443\u0449\u0438\u0435 \u043d\u0443\u043b\u0438)", None))
        self.csv_unescape.setText(QCoreApplication.translate("DialogSettings", u"\u041e\u0447\u0438\u0449\u0430\u0442\u044c HTML-\u043a\u043e\u0434\u044b \u0432 \u0442\u0435\u043a\u0441\u0442\u0435 CSV \u0444\u0430\u0439\u043b\u043e\u0432", None))
        self.label_9.setText(QCoreApplication.translate("DialogSettings", u"\u0420\u0430\u0437\u043c\u0435\u0440 \u0431\u043e\u043b\u044c\u0448\u0438\u0445 \u0444\u0430\u0439\u043b\u043e\u0432 (\u041c\u0411)", None))
        self.tabData.setTabText(self.tabData.indexOf(self.sheetParsing), QCoreApplication.translate("DialogSettings", u"\u0427\u0442\u0435\u043d\u0438\u0435 \u0444\u0430\u0439\u043b\u043e\u0432", None))
        self.tabData.setTabText(self.tabData.indexOf(self.sheetCommon), QCoreApplication.translate("DialogSettings", u"\u041e\u0431\u0449\u0438\u0435", None))
        self.btnOK.setText(QCoreApplication.translate("DialogSettings", u"OK", None))
        self.btnCancel.setText(QCoreApplication.translate("DialogSettings", u"\u041e\u0442\u043c\u0435\u043d\u0430", None))
    # retranslateUi

