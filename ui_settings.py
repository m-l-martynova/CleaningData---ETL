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
    QFormLayout, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QSizePolicy,
    QSpinBox, QTabWidget, QVBoxLayout, QWidget)

class Ui_DialogSettings(object):
    def setupUi(self, DialogSettings):
        if not DialogSettings.objectName():
            DialogSettings.setObjectName(u"DialogSettings")
        DialogSettings.resize(451, 510)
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

        self.frCheckBoxLoad = QFrame(self.sheetParsing)
        self.frCheckBoxLoad.setObjectName(u"frCheckBoxLoad")
        self.frCheckBoxLoad.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCheckBoxLoad.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_4 = QVBoxLayout(self.frCheckBoxLoad)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.verticalLayout_4.setContentsMargins(0, 0, 0, 0)
        self.chb_count_rows_preview = QCheckBox(self.frCheckBoxLoad)
        self.chb_count_rows_preview.setObjectName(u"chb_count_rows_preview")

        self.verticalLayout_4.addWidget(self.chb_count_rows_preview)

        self.chb_count_rows = QCheckBox(self.frCheckBoxLoad)
        self.chb_count_rows.setObjectName(u"chb_count_rows")
        self.chb_count_rows.setChecked(True)

        self.verticalLayout_4.addWidget(self.chb_count_rows)

        self.search_dimension = QCheckBox(self.frCheckBoxLoad)
        self.search_dimension.setObjectName(u"search_dimension")
        self.search_dimension.setChecked(True)

        self.verticalLayout_4.addWidget(self.search_dimension)

        self.csv_unescape = QCheckBox(self.frCheckBoxLoad)
        self.csv_unescape.setObjectName(u"csv_unescape")

        self.verticalLayout_4.addWidget(self.csv_unescape)

        self.dtype = QCheckBox(self.frCheckBoxLoad)
        self.dtype.setObjectName(u"dtype")

        self.verticalLayout_4.addWidget(self.dtype)


        self.verticalLayout_3.addWidget(self.frCheckBoxLoad)

        self.frBigFileLoad = QFrame(self.sheetParsing)
        self.frBigFileLoad.setObjectName(u"frBigFileLoad")
        self.frBigFileLoad.setFrameShape(QFrame.Shape.StyledPanel)
        self.frBigFileLoad.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_4 = QHBoxLayout(self.frBigFileLoad)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.horizontalLayout_4.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout_5 = QHBoxLayout()
        self.horizontalLayout_5.setObjectName(u"horizontalLayout_5")
        self.horizontalLayout_5.setContentsMargins(-1, -1, 12, -1)
        self.label_9 = QLabel(self.frBigFileLoad)
        self.label_9.setObjectName(u"label_9")

        self.horizontalLayout_5.addWidget(self.label_9)

        self.big_file_size = QSpinBox(self.frBigFileLoad)
        self.big_file_size.setObjectName(u"big_file_size")
        self.big_file_size.setMinimumSize(QSize(120, 0))
        self.big_file_size.setMaximumSize(QSize(120, 16777215))

        self.horizontalLayout_5.addWidget(self.big_file_size)


        self.horizontalLayout_4.addLayout(self.horizontalLayout_5)


        self.verticalLayout_3.addWidget(self.frBigFileLoad)

        self.tabData.addTab(self.sheetParsing, "")
        self.sheetSaveConfig = QWidget()
        self.sheetSaveConfig.setObjectName(u"sheetSaveConfig")
        self.verticalLayout_5 = QVBoxLayout(self.sheetSaveConfig)
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.verticalLayout_5.setContentsMargins(0, 0, 0, 0)
        self.frSaveParam = QFrame(self.sheetSaveConfig)
        self.frSaveParam.setObjectName(u"frSaveParam")
        self.frSaveParam.setFrameShape(QFrame.Shape.StyledPanel)
        self.frSaveParam.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_7 = QHBoxLayout(self.frSaveParam)
        self.horizontalLayout_7.setObjectName(u"horizontalLayout_7")
        self.horizontalLayout_7.setContentsMargins(0, 0, 0, 0)
        self.formLayout_2 = QFormLayout()
        self.formLayout_2.setObjectName(u"formLayout_2")
        self.label_10 = QLabel(self.frSaveParam)
        self.label_10.setObjectName(u"label_10")

        self.formLayout_2.setWidget(0, QFormLayout.ItemRole.LabelRole, self.label_10)

        self.xlsx_engine_2 = QComboBox(self.frSaveParam)
        self.xlsx_engine_2.setObjectName(u"xlsx_engine_2")

        self.formLayout_2.setWidget(0, QFormLayout.ItemRole.FieldRole, self.xlsx_engine_2)

        self.label_11 = QLabel(self.frSaveParam)
        self.label_11.setObjectName(u"label_11")

        self.formLayout_2.setWidget(1, QFormLayout.ItemRole.LabelRole, self.label_11)

        self.big_excel_size = QSpinBox(self.frSaveParam)
        self.big_excel_size.setObjectName(u"big_excel_size")
        self.big_excel_size.setValue(2)

        self.formLayout_2.setWidget(1, QFormLayout.ItemRole.FieldRole, self.big_excel_size)

        self.label_12 = QLabel(self.frSaveParam)
        self.label_12.setObjectName(u"label_12")

        self.formLayout_2.setWidget(2, QFormLayout.ItemRole.LabelRole, self.label_12)

        self.big_csv_size = QSpinBox(self.frSaveParam)
        self.big_csv_size.setObjectName(u"big_csv_size")
        self.big_csv_size.setValue(10)

        self.formLayout_2.setWidget(2, QFormLayout.ItemRole.FieldRole, self.big_csv_size)


        self.horizontalLayout_7.addLayout(self.formLayout_2)


        self.verticalLayout_5.addWidget(self.frSaveParam)

        self.frCheckBox = QFrame(self.sheetSaveConfig)
        self.frCheckBox.setObjectName(u"frCheckBox")
        self.frCheckBox.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCheckBox.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_9 = QHBoxLayout(self.frCheckBox)
        self.horizontalLayout_9.setObjectName(u"horizontalLayout_9")
        self.horizontalLayout_9.setContentsMargins(0, 0, 0, 0)
        self.convert_string_dates = QCheckBox(self.frCheckBox)
        self.convert_string_dates.setObjectName(u"convert_string_dates")

        self.horizontalLayout_9.addWidget(self.convert_string_dates)


        self.verticalLayout_5.addWidget(self.frCheckBox)

        self.frEmpty_1 = QFrame(self.sheetSaveConfig)
        self.frEmpty_1.setObjectName(u"frEmpty_1")
        self.frEmpty_1.setFrameShape(QFrame.Shape.StyledPanel)
        self.frEmpty_1.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_10 = QHBoxLayout(self.frEmpty_1)
        self.horizontalLayout_10.setObjectName(u"horizontalLayout_10")
        self.horizontalLayout_10.setContentsMargins(0, 0, 0, 0)

        self.verticalLayout_5.addWidget(self.frEmpty_1)

        self.frEmpty_2 = QFrame(self.sheetSaveConfig)
        self.frEmpty_2.setObjectName(u"frEmpty_2")
        self.frEmpty_2.setFrameShape(QFrame.Shape.StyledPanel)
        self.frEmpty_2.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_8 = QHBoxLayout(self.frEmpty_2)
        self.horizontalLayout_8.setObjectName(u"horizontalLayout_8")
        self.horizontalLayout_8.setContentsMargins(0, 0, 0, 0)

        self.verticalLayout_5.addWidget(self.frEmpty_2)

        self.verticalLayout_5.setStretch(3, 1)
        self.tabData.addTab(self.sheetSaveConfig, "")
        self.sheetCommon = QWidget()
        self.sheetCommon.setObjectName(u"sheetCommon")
        self.verticalLayout_6 = QVBoxLayout(self.sheetCommon)
        self.verticalLayout_6.setObjectName(u"verticalLayout_6")
        self.verticalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.frFolders = QFrame(self.sheetCommon)
        self.frFolders.setObjectName(u"frFolders")
        self.frFolders.setFrameShape(QFrame.Shape.StyledPanel)
        self.frFolders.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_11 = QHBoxLayout(self.frFolders)
        self.horizontalLayout_11.setObjectName(u"horizontalLayout_11")
        self.horizontalLayout_11.setContentsMargins(0, 0, 0, 0)
        self.gridLayout = QGridLayout()
        self.gridLayout.setObjectName(u"gridLayout")
        self.btnChoiceLoadFolder = QPushButton(self.frFolders)
        self.btnChoiceLoadFolder.setObjectName(u"btnChoiceLoadFolder")
        self.btnChoiceLoadFolder.setMinimumSize(QSize(25, 0))
        self.btnChoiceLoadFolder.setMaximumSize(QSize(25, 16777215))

        self.gridLayout.addWidget(self.btnChoiceLoadFolder, 1, 2, 1, 1)

        self.default_save_dir_name = QLineEdit(self.frFolders)
        self.default_save_dir_name.setObjectName(u"default_save_dir_name")

        self.gridLayout.addWidget(self.default_save_dir_name, 2, 1, 1, 1)

        self.btnChoiceSaveFolder = QPushButton(self.frFolders)
        self.btnChoiceSaveFolder.setObjectName(u"btnChoiceSaveFolder")
        self.btnChoiceSaveFolder.setMinimumSize(QSize(25, 0))
        self.btnChoiceSaveFolder.setMaximumSize(QSize(25, 16777215))

        self.gridLayout.addWidget(self.btnChoiceSaveFolder, 2, 2, 1, 1)

        self.label_16 = QLabel(self.frFolders)
        self.label_16.setObjectName(u"label_16")

        self.gridLayout.addWidget(self.label_16, 0, 0, 1, 1)

        self.btnChoiceConfigFolder = QPushButton(self.frFolders)
        self.btnChoiceConfigFolder.setObjectName(u"btnChoiceConfigFolder")
        self.btnChoiceConfigFolder.setMinimumSize(QSize(25, 0))
        self.btnChoiceConfigFolder.setMaximumSize(QSize(25, 16777215))

        self.gridLayout.addWidget(self.btnChoiceConfigFolder, 0, 2, 1, 1)

        self.label_13 = QLabel(self.frFolders)
        self.label_13.setObjectName(u"label_13")

        self.gridLayout.addWidget(self.label_13, 2, 0, 1, 1)

        self.config_dir_name = QLineEdit(self.frFolders)
        self.config_dir_name.setObjectName(u"config_dir_name")

        self.gridLayout.addWidget(self.config_dir_name, 0, 1, 1, 1)

        self.default_load_dir_name = QLineEdit(self.frFolders)
        self.default_load_dir_name.setObjectName(u"default_load_dir_name")

        self.gridLayout.addWidget(self.default_load_dir_name, 1, 1, 1, 1)

        self.label_15 = QLabel(self.frFolders)
        self.label_15.setObjectName(u"label_15")

        self.gridLayout.addWidget(self.label_15, 1, 0, 1, 1)


        self.horizontalLayout_11.addLayout(self.gridLayout)


        self.verticalLayout_6.addWidget(self.frFolders)

        self.frCheckBoxCommon = QFrame(self.sheetCommon)
        self.frCheckBoxCommon.setObjectName(u"frCheckBoxCommon")
        self.frCheckBoxCommon.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCheckBoxCommon.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_7 = QVBoxLayout(self.frCheckBoxCommon)
        self.verticalLayout_7.setObjectName(u"verticalLayout_7")
        self.verticalLayout_7.setContentsMargins(0, 0, 0, 0)
        self.open_last_dir = QCheckBox(self.frCheckBoxCommon)
        self.open_last_dir.setObjectName(u"open_last_dir")

        self.verticalLayout_7.addWidget(self.open_last_dir)

        self.auto_save = QCheckBox(self.frCheckBoxCommon)
        self.auto_save.setObjectName(u"auto_save")

        self.verticalLayout_7.addWidget(self.auto_save)


        self.verticalLayout_6.addWidget(self.frCheckBoxCommon)

        self.frame_4 = QFrame(self.sheetCommon)
        self.frame_4.setObjectName(u"frame_4")
        self.frame_4.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_4.setFrameShadow(QFrame.Shadow.Raised)

        self.verticalLayout_6.addWidget(self.frame_4)

        self.frame_5 = QFrame(self.sheetCommon)
        self.frame_5.setObjectName(u"frame_5")
        self.frame_5.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_5.setFrameShadow(QFrame.Shadow.Raised)

        self.verticalLayout_6.addWidget(self.frame_5)

        self.frame_6 = QFrame(self.sheetCommon)
        self.frame_6.setObjectName(u"frame_6")
        self.frame_6.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_6.setFrameShadow(QFrame.Shadow.Raised)

        self.verticalLayout_6.addWidget(self.frame_6)

        self.verticalLayout_6.setStretch(4, 1)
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

        self.tabData.setCurrentIndex(2)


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
        self.csv_unescape.setText(QCoreApplication.translate("DialogSettings", u"\u041e\u0447\u0438\u0449\u0430\u0442\u044c HTML-\u043a\u043e\u0434\u044b \u0432 \u0442\u0435\u043a\u0441\u0442\u0435 CSV \u0444\u0430\u0439\u043b\u043e\u0432", None))
        self.dtype.setText(QCoreApplication.translate("DialogSettings", u"\u0427\u0438\u0442\u0430\u0442\u044c \u043a\u0430\u043a \u0442\u0435\u043a\u0441\u0442 Excel \u0444\u0430\u0439\u043b\u044b (\u0441\u043e\u0445\u0440\u0430\u043d\u044f\u0442\u044c \u0432\u0435\u0434\u0443\u0449\u0438\u0435 \u043d\u0443\u043b\u0438)", None))
        self.label_9.setText(QCoreApplication.translate("DialogSettings", u"\u041f\u0440\u0438 \u043a\u0430\u043a\u043e\u043c \u0440\u0430\u0437\u043c\u0435\u0440\u0435 \u0441\u0447\u0438\u0442\u0430\u0442\u044c \u0444\u0430\u0439\u043b \u0431\u043e\u043b\u044c\u0448\u0438\u043c (\u041c\u0411)", None))
        self.tabData.setTabText(self.tabData.indexOf(self.sheetParsing), QCoreApplication.translate("DialogSettings", u"\u0427\u0442\u0435\u043d\u0438\u0435 \u0444\u0430\u0439\u043b\u043e\u0432", None))
        self.label_10.setText(QCoreApplication.translate("DialogSettings", u" \u0414\u0432\u0438\u0436\u043e\u043a \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u043e\u0432 Excel \u0441 \u0440\u0430\u0441\u0448\u0438\u0440\u0435\u043d\u0438\u0435\u043c .xlsx", None))
        self.label_11.setText(QCoreApplication.translate("DialogSettings", u"\u041f\u0440\u0438 \u043a\u0430\u043a\u043e\u043c \u0440\u0430\u0437\u043c\u0435\u0440\u0435 \u0441\u0447\u0438\u0442\u0430\u0442\u044c \u0444\u0430\u0439\u043b .xlsx \u0431\u043e\u043b\u044c\u0448\u0438\u043c (\u041c\u0411)", None))
        self.label_12.setText(QCoreApplication.translate("DialogSettings", u"\u041f\u0440\u0438 \u043a\u0430\u043a\u043e\u043c \u0440\u0430\u0437\u043c\u0435\u0440\u0435 \u0441\u0447\u0438\u0442\u0430\u0442\u044c \u0444\u0430\u0439\u043b .csv \u0431\u043e\u043b\u044c\u0448\u0438\u043c (\u041c\u0411)", None))
        self.convert_string_dates.setText(QCoreApplication.translate("DialogSettings", u"\u041a\u043e\u043d\u0432\u0435\u0440\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0438 \u0432 \u0434\u0430\u0442\u044b", None))
        self.tabData.setTabText(self.tabData.indexOf(self.sheetSaveConfig), QCoreApplication.translate("DialogSettings", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0435\u043d\u0438\u0435 \u0444\u0430\u0439\u043b\u043e\u0432", None))
        self.btnChoiceLoadFolder.setText(QCoreApplication.translate("DialogSettings", u"...", None))
        self.btnChoiceLoadFolder.setProperty(u"tag", QCoreApplication.translate("DialogSettings", u"load", None))
        self.default_save_dir_name.setText(QCoreApplication.translate("DialogSettings", u"result", None))
        self.default_save_dir_name.setProperty(u"tag", QCoreApplication.translate("DialogSettings", u"save", None))
        self.btnChoiceSaveFolder.setText(QCoreApplication.translate("DialogSettings", u"...", None))
        self.btnChoiceSaveFolder.setProperty(u"tag", QCoreApplication.translate("DialogSettings", u"save", None))
        self.label_16.setText(QCoreApplication.translate("DialogSettings", u"\u041f\u0430\u043f\u043a\u0430 \u0434\u043b\u044f \u0444\u0430\u0439\u043b\u0430 \u043d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0438", None))
        self.label_16.setProperty(u"tag", QCoreApplication.translate("DialogSettings", u"config", None))
        self.btnChoiceConfigFolder.setText(QCoreApplication.translate("DialogSettings", u"...", None))
        self.btnChoiceConfigFolder.setProperty(u"tag", QCoreApplication.translate("DialogSettings", u"config", None))
        self.label_13.setText(QCoreApplication.translate("DialogSettings", u"\u041f\u0430\u043f\u043a\u0430 \u043f\u043e \u0443\u043c\u043e\u043b\u0447\u0430\u043d\u0438\u044e \u0434\u043b\u044f \u0441\u043e\u0445\u0440\u0430\u043d\u0435\u043d\u0438\u044f \u0444\u0430\u0439\u043b\u043e\u0432", None))
        self.label_13.setProperty(u"tag", QCoreApplication.translate("DialogSettings", u"save", None))
        self.config_dir_name.setProperty(u"tag", QCoreApplication.translate("DialogSettings", u"config", None))
        self.default_load_dir_name.setText(QCoreApplication.translate("DialogSettings", u"source", None))
        self.default_load_dir_name.setProperty(u"tag", QCoreApplication.translate("DialogSettings", u"load", None))
        self.label_15.setText(QCoreApplication.translate("DialogSettings", u"\u041f\u0430\u043f\u043a\u0430 \u043f\u043e \u0443\u043c\u043e\u043b\u0447\u0430\u043d\u0438\u044e \u0434\u043b\u044f \u0437\u0430\u0433\u0440\u0443\u0437\u043a\u0438 \u0444\u0430\u0439\u043b\u043e\u0432", None))
        self.label_15.setProperty(u"tag", QCoreApplication.translate("DialogSettings", u"load", None))
        self.open_last_dir.setText(QCoreApplication.translate("DialogSettings", u"\u041e\u0442\u043a\u0440\u044b\u0432\u0430\u0442\u044c \u043f\u043e\u0441\u043b\u0435\u0434\u043d\u044e\u044e \u0443\u043a\u0430\u0437\u0430\u043d\u043d\u0443\u044e \u043f\u0430\u043f\u043a\u0443", None))
        self.auto_save.setText(QCoreApplication.translate("DialogSettings", u"\u041f\u0440\u0435\u0434\u043b\u0430\u0433\u0430\u0442\u044c \u0441\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u0434\u0430\u043d\u043d\u044b\u0435 \u0432 \u0444\u0430\u0439\u043b \u043f\u0435\u0440\u0435\u0434 \u0437\u0430\u043a\u0440\u044b\u0442\u0438\u0435\u043c \u043f\u0440\u043e\u0433\u0440\u0430\u043c\u043c\u044b", None))
        self.tabData.setTabText(self.tabData.indexOf(self.sheetCommon), QCoreApplication.translate("DialogSettings", u"\u041e\u0431\u0449\u0438\u0435", None))
        self.btnOK.setText(QCoreApplication.translate("DialogSettings", u"OK", None))
        self.btnCancel.setText(QCoreApplication.translate("DialogSettings", u"\u041e\u0442\u043c\u0435\u043d\u0430", None))
    # retranslateUi

