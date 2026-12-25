# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFormLayout,
    QFrame, QHBoxLayout, QLabel, QLineEdit,
    QMainWindow, QMenu, QMenuBar, QPlainTextEdit,
    QPushButton, QScrollArea, QSizePolicy, QStatusBar,
    QTabWidget, QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1106, 790)
        self.actLoadFile = QAction(MainWindow)
        self.actLoadFile.setObjectName(u"actLoadFile")
        self.actLoadFiles = QAction(MainWindow)
        self.actLoadFiles.setObjectName(u"actLoadFiles")
        self.actShowSettings = QAction(MainWindow)
        self.actShowSettings.setObjectName(u"actShowSettings")
        self.actEditRow = QAction(MainWindow)
        self.actEditRow.setObjectName(u"actEditRow")
        self.actEditRow.setEnabled(False)
        self.actEditRow.setMenuRole(QAction.MenuRole.NoRole)
        self.actUndo = QAction(MainWindow)
        self.actUndo.setObjectName(u"actUndo")
        self.actUndo.setMenuRole(QAction.MenuRole.NoRole)
        self.actRedo = QAction(MainWindow)
        self.actRedo.setObjectName(u"actRedo")
        self.actRedo.setMenuRole(QAction.MenuRole.NoRole)
        self.actSaveToFile = QAction(MainWindow)
        self.actSaveToFile.setObjectName(u"actSaveToFile")
        self.actSaveToFile.setMenuRole(QAction.MenuRole.NoRole)
        self.actModeHandEdit = QAction(MainWindow)
        self.actModeHandEdit.setObjectName(u"actModeHandEdit")
        self.actModeHandEdit.setCheckable(True)
        self.actModeHandEdit.setMenuRole(QAction.MenuRole.NoRole)
        self.actModeLoadAllSheets = QAction(MainWindow)
        self.actModeLoadAllSheets.setObjectName(u"actModeLoadAllSheets")
        self.actModeLoadAllSheets.setCheckable(True)
        self.actModeLoadAllSheets.setChecked(True)
        self.actModeLoadAllSheets.setMenuRole(QAction.MenuRole.NoRole)
        self.actInsertRowAbove = QAction(MainWindow)
        self.actInsertRowAbove.setObjectName(u"actInsertRowAbove")
        self.actInsertRowAbove.setEnabled(False)
        self.actInsertRowAbove.setMenuRole(QAction.MenuRole.NoRole)
        self.actInsertRowEnd = QAction(MainWindow)
        self.actInsertRowEnd.setObjectName(u"actInsertRowEnd")
        self.actInsertRowEnd.setEnabled(False)
        self.actInsertRowEnd.setMenuRole(QAction.MenuRole.NoRole)
        self.actSaveDf = QAction(MainWindow)
        self.actSaveDf.setObjectName(u"actSaveDf")
        self.actSaveDf.setMenuRole(QAction.MenuRole.NoRole)
        self.actLoadDf = QAction(MainWindow)
        self.actLoadDf.setObjectName(u"actLoadDf")
        self.actLoadDf.setMenuRole(QAction.MenuRole.NoRole)
        self.actUnselect = QAction(MainWindow)
        self.actUnselect.setObjectName(u"actUnselect")
        self.actUnselect.setMenuRole(QAction.MenuRole.NoRole)
        self.actDeleteSelected = QAction(MainWindow)
        self.actDeleteSelected.setObjectName(u"actDeleteSelected")
        self.actDeleteSelected.setMenuRole(QAction.MenuRole.NoRole)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.horizontalLayout = QHBoxLayout(self.centralwidget)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.frLeft = QFrame(self.centralwidget)
        self.frLeft.setObjectName(u"frLeft")
        self.frLeft.setMinimumSize(QSize(300, 0))
        self.frLeft.setStyleSheet(u"")
        self.frLeft.setFrameShape(QFrame.Shape.StyledPanel)
        self.frLeft.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout = QVBoxLayout(self.frLeft)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.frTitleSource = QFrame(self.frLeft)
        self.frTitleSource.setObjectName(u"frTitleSource")
        self.frTitleSource.setMinimumSize(QSize(0, 30))
        self.frTitleSource.setFrameShape(QFrame.Shape.StyledPanel)
        self.frTitleSource.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_4 = QHBoxLayout(self.frTitleSource)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.horizontalLayout_4.setContentsMargins(0, 0, 0, 0)
        self.label_6 = QLabel(self.frTitleSource)
        self.label_6.setObjectName(u"label_6")

        self.horizontalLayout_4.addWidget(self.label_6)


        self.verticalLayout.addWidget(self.frTitleSource)

        self.frSourceData = QFrame(self.frLeft)
        self.frSourceData.setObjectName(u"frSourceData")
        self.frSourceData.setFrameShape(QFrame.Shape.StyledPanel)
        self.frSourceData.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_5 = QHBoxLayout(self.frSourceData)
        self.horizontalLayout_5.setObjectName(u"horizontalLayout_5")
        self.horizontalLayout_5.setContentsMargins(0, 0, 0, 0)
        self.frWidgetsSourceData = QFrame(self.frSourceData)
        self.frWidgetsSourceData.setObjectName(u"frWidgetsSourceData")
        self.frWidgetsSourceData.setMinimumSize(QSize(0, 40))
        self.frWidgetsSourceData.setFrameShape(QFrame.Shape.StyledPanel)
        self.frWidgetsSourceData.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_2 = QHBoxLayout(self.frWidgetsSourceData)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.label_2 = QLabel(self.frWidgetsSourceData)
        self.label_2.setObjectName(u"label_2")

        self.horizontalLayout_2.addWidget(self.label_2)

        self.cbFileType = QComboBox(self.frWidgetsSourceData)
        self.cbFileType.addItem("")
        self.cbFileType.addItem("")
        self.cbFileType.addItem("")
        self.cbFileType.setObjectName(u"cbFileType")
        self.cbFileType.setMinimumSize(QSize(75, 0))

        self.horizontalLayout_2.addWidget(self.cbFileType)

        self.label = QLabel(self.frWidgetsSourceData)
        self.label.setObjectName(u"label")

        self.horizontalLayout_2.addWidget(self.label)

        self.leChoiceFile = QLineEdit(self.frWidgetsSourceData)
        self.leChoiceFile.setObjectName(u"leChoiceFile")
        self.leChoiceFile.setStyleSheet(u"background-color: transparent;")
        self.leChoiceFile.setReadOnly(True)

        self.horizontalLayout_2.addWidget(self.leChoiceFile)

        self.btnLoadFile = QPushButton(self.frWidgetsSourceData)
        self.btnLoadFile.setObjectName(u"btnLoadFile")
        self.btnLoadFile.setMinimumSize(QSize(120, 0))
        self.btnLoadFile.setMaximumSize(QSize(120, 16777215))

        self.horizontalLayout_2.addWidget(self.btnLoadFile)

        self.btnLoadFiles = QPushButton(self.frWidgetsSourceData)
        self.btnLoadFiles.setObjectName(u"btnLoadFiles")
        self.btnLoadFiles.setMinimumSize(QSize(120, 0))
        self.btnLoadFiles.setMaximumSize(QSize(120, 16777215))

        self.horizontalLayout_2.addWidget(self.btnLoadFiles)

        self.chbLoadAllSheets = QCheckBox(self.frWidgetsSourceData)
        self.chbLoadAllSheets.setObjectName(u"chbLoadAllSheets")
        self.chbLoadAllSheets.setChecked(True)

        self.horizontalLayout_2.addWidget(self.chbLoadAllSheets)


        self.horizontalLayout_5.addWidget(self.frWidgetsSourceData)


        self.verticalLayout.addWidget(self.frSourceData)

        self.frData = QFrame(self.frLeft)
        self.frData.setObjectName(u"frData")
        self.frData.setFrameShape(QFrame.Shape.StyledPanel)
        self.frData.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_2 = QVBoxLayout(self.frData)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.frDataButtons = QFrame(self.frData)
        self.frDataButtons.setObjectName(u"frDataButtons")
        self.frDataButtons.setMinimumSize(QSize(0, 40))
        self.frDataButtons.setFrameShape(QFrame.Shape.StyledPanel)
        self.frDataButtons.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_3 = QHBoxLayout(self.frDataButtons)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.cbSelectMode = QComboBox(self.frDataButtons)
        self.cbSelectMode.addItem("")
        self.cbSelectMode.addItem("")
        self.cbSelectMode.addItem("")
        self.cbSelectMode.addItem("")
        self.cbSelectMode.setObjectName(u"cbSelectMode")
        self.cbSelectMode.setEnabled(True)
        self.cbSelectMode.setMinimumSize(QSize(125, 0))

        self.horizontalLayout_3.addWidget(self.cbSelectMode)

        self.btnUnselect = QPushButton(self.frDataButtons)
        self.btnUnselect.setObjectName(u"btnUnselect")
        self.btnUnselect.setMinimumSize(QSize(125, 0))

        self.horizontalLayout_3.addWidget(self.btnUnselect)

        self.btnDeleteSelected = QPushButton(self.frDataButtons)
        self.btnDeleteSelected.setObjectName(u"btnDeleteSelected")
        self.btnDeleteSelected.setMinimumSize(QSize(125, 0))

        self.horizontalLayout_3.addWidget(self.btnDeleteSelected)

        self.chbApplyAll = QCheckBox(self.frDataButtons)
        self.chbApplyAll.setObjectName(u"chbApplyAll")

        self.horizontalLayout_3.addWidget(self.chbApplyAll)

        self.frame_4 = QFrame(self.frDataButtons)
        self.frame_4.setObjectName(u"frame_4")
        self.frame_4.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_4.setFrameShadow(QFrame.Shadow.Raised)

        self.horizontalLayout_3.addWidget(self.frame_4)

        self.horizontalLayout_3.setStretch(4, 1)

        self.verticalLayout_2.addWidget(self.frDataButtons)

        self.tabData = QTabWidget(self.frData)
        self.tabData.setObjectName(u"tabData")
        self.tab = QWidget()
        self.tab.setObjectName(u"tab")
        self.tabData.addTab(self.tab, "")

        self.verticalLayout_2.addWidget(self.tabData)


        self.verticalLayout.addWidget(self.frData)

        self.verticalLayout.setStretch(2, 1)

        self.horizontalLayout.addWidget(self.frLeft)

        self.lineVert = QFrame(self.centralwidget)
        self.lineVert.setObjectName(u"lineVert")
        self.lineVert.setFrameShape(QFrame.Shape.VLine)
        self.lineVert.setFrameShadow(QFrame.Shadow.Sunken)

        self.horizontalLayout.addWidget(self.lineVert)

        self.frRight = QFrame(self.centralwidget)
        self.frRight.setObjectName(u"frRight")
        self.frRight.setMinimumSize(QSize(350, 0))
        self.frRight.setFrameShape(QFrame.Shape.StyledPanel)
        self.frRight.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_6 = QVBoxLayout(self.frRight)
        self.verticalLayout_6.setSpacing(6)
        self.verticalLayout_6.setObjectName(u"verticalLayout_6")
        self.verticalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.label_8 = QLabel(self.frRight)
        self.label_8.setObjectName(u"label_8")
        self.label_8.setMargin(0)

        self.verticalLayout_6.addWidget(self.label_8)

        self.verticalLayout_4 = QVBoxLayout()
        self.verticalLayout_4.setSpacing(10)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.verticalLayout_4.setContentsMargins(-1, 0, -1, -1)
        self.ptxtFileInfo = QPlainTextEdit(self.frRight)
        self.ptxtFileInfo.setObjectName(u"ptxtFileInfo")
        self.ptxtFileInfo.setMinimumSize(QSize(0, 0))
        self.ptxtFileInfo.setMaximumSize(QSize(16777215, 45))
        self.ptxtFileInfo.setStyleSheet(u"background-color: transparent; border: none;")

        self.verticalLayout_4.addWidget(self.ptxtFileInfo)

        self.lbMacros = QLabel(self.frRight)
        self.lbMacros.setObjectName(u"lbMacros")
        font = QFont()
        font.setBold(True)
        self.lbMacros.setFont(font)

        self.verticalLayout_4.addWidget(self.lbMacros)

        self.frDimensionTable = QFrame(self.frRight)
        self.frDimensionTable.setObjectName(u"frDimensionTable")
        self.frDimensionTable.setMinimumSize(QSize(0, 0))
        self.frDimensionTable.setFrameShape(QFrame.Shape.StyledPanel)
        self.frDimensionTable.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_9 = QHBoxLayout(self.frDimensionTable)
        self.horizontalLayout_9.setObjectName(u"horizontalLayout_9")
        self.horizontalLayout_9.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout_8 = QHBoxLayout()
        self.horizontalLayout_8.setObjectName(u"horizontalLayout_8")
        self.lbRowCount = QLabel(self.frDimensionTable)
        self.lbRowCount.setObjectName(u"lbRowCount")

        self.horizontalLayout_8.addWidget(self.lbRowCount)

        self.lbColumnCount = QLabel(self.frDimensionTable)
        self.lbColumnCount.setObjectName(u"lbColumnCount")

        self.horizontalLayout_8.addWidget(self.lbColumnCount)


        self.horizontalLayout_9.addLayout(self.horizontalLayout_8)


        self.verticalLayout_4.addWidget(self.frDimensionTable)

        self.tabInfo = QTabWidget(self.frRight)
        self.tabInfo.setObjectName(u"tabInfo")
        self.tabInfo.setMinimumSize(QSize(0, 100))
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
        self.tab_1 = QWidget()
        self.tab_1.setObjectName(u"tab_1")
        self.horizontalLayout_7 = QHBoxLayout(self.tab_1)
        self.horizontalLayout_7.setObjectName(u"horizontalLayout_7")
        self.tabInfo.addTab(self.tab_1, "")

        self.verticalLayout_4.addWidget(self.tabInfo)

        self.frame = QFrame(self.frRight)
        self.frame.setObjectName(u"frame")
        self.frame.setMinimumSize(QSize(0, 20))
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_3 = QVBoxLayout(self.frame)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")

        self.verticalLayout_4.addWidget(self.frame)


        self.verticalLayout_6.addLayout(self.verticalLayout_4)

        self.verticalLayout_5 = QVBoxLayout()
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.frTransformation = QFrame(self.frRight)
        self.frTransformation.setObjectName(u"frTransformation")
        self.frTransformation.setMinimumSize(QSize(0, 0))
        self.frTransformation.setFrameShape(QFrame.Shape.StyledPanel)
        self.frTransformation.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_7 = QVBoxLayout(self.frTransformation)
        self.verticalLayout_7.setObjectName(u"verticalLayout_7")
        self.verticalLayout_7.setContentsMargins(0, 0, 0, 0)
        self.frCaptionTransform = QFrame(self.frTransformation)
        self.frCaptionTransform.setObjectName(u"frCaptionTransform")
        self.frCaptionTransform.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCaptionTransform.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_8 = QVBoxLayout(self.frCaptionTransform)
        self.verticalLayout_8.setObjectName(u"verticalLayout_8")
        self.verticalLayout_8.setContentsMargins(0, 0, 0, 0)
        self.label_3 = QLabel(self.frCaptionTransform)
        self.label_3.setObjectName(u"label_3")

        self.verticalLayout_8.addWidget(self.label_3)

        self.ptxtTransformInstruction = QPlainTextEdit(self.frCaptionTransform)
        self.ptxtTransformInstruction.setObjectName(u"ptxtTransformInstruction")
        self.ptxtTransformInstruction.setMinimumSize(QSize(0, 30))
        self.ptxtTransformInstruction.setMaximumSize(QSize(16777215, 70))
        self.ptxtTransformInstruction.setStyleSheet(u"background-color: transparent; border: none;")

        self.verticalLayout_8.addWidget(self.ptxtTransformInstruction)

        self.cbChooseTransform = QComboBox(self.frCaptionTransform)
        self.cbChooseTransform.addItem("")
        self.cbChooseTransform.addItem("")
        self.cbChooseTransform.setObjectName(u"cbChooseTransform")

        self.verticalLayout_8.addWidget(self.cbChooseTransform)


        self.verticalLayout_7.addWidget(self.frCaptionTransform)

        self.frTransformControls = QFrame(self.frTransformation)
        self.frTransformControls.setObjectName(u"frTransformControls")
        self.frTransformControls.setFrameShape(QFrame.Shape.StyledPanel)
        self.frTransformControls.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_10 = QHBoxLayout(self.frTransformControls)
        self.horizontalLayout_10.setObjectName(u"horizontalLayout_10")
        self.horizontalLayout_10.setContentsMargins(0, 0, 0, 0)
        self.scrollArea = QScrollArea(self.frTransformControls)
        self.scrollArea.setObjectName(u"scrollArea")
        self.scrollArea.setWidgetResizable(True)
        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName(u"scrollAreaWidgetContents")
        self.scrollAreaWidgetContents.setGeometry(QRect(0, 0, 340, 113))
        self.horizontalLayout_11 = QHBoxLayout(self.scrollAreaWidgetContents)
        self.horizontalLayout_11.setObjectName(u"horizontalLayout_11")
        self.horizontalLayout_11.setContentsMargins(0, 0, 0, 0)
        self.formLayoutTransformControls = QFormLayout()
        self.formLayoutTransformControls.setObjectName(u"formLayoutTransformControls")

        self.horizontalLayout_11.addLayout(self.formLayoutTransformControls)

        self.scrollArea.setWidget(self.scrollAreaWidgetContents)

        self.horizontalLayout_10.addWidget(self.scrollArea)


        self.verticalLayout_7.addWidget(self.frTransformControls)

        self.frTransformBtn = QFrame(self.frTransformation)
        self.frTransformBtn.setObjectName(u"frTransformBtn")
        self.frTransformBtn.setFrameShape(QFrame.Shape.StyledPanel)
        self.frTransformBtn.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_6 = QHBoxLayout(self.frTransformBtn)
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.horizontalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.btnApplyTransform = QPushButton(self.frTransformBtn)
        self.btnApplyTransform.setObjectName(u"btnApplyTransform")

        self.horizontalLayout_6.addWidget(self.btnApplyTransform)


        self.verticalLayout_7.addWidget(self.frTransformBtn)

        self.verticalLayout_7.setStretch(1, 1)

        self.verticalLayout_5.addWidget(self.frTransformation)

        self.frLoading = QFrame(self.frRight)
        self.frLoading.setObjectName(u"frLoading")
        self.frLoading.setFrameShape(QFrame.Shape.StyledPanel)
        self.frLoading.setFrameShadow(QFrame.Shadow.Raised)

        self.verticalLayout_5.addWidget(self.frLoading)

        self.btnSaveToFile = QPushButton(self.frRight)
        self.btnSaveToFile.setObjectName(u"btnSaveToFile")

        self.verticalLayout_5.addWidget(self.btnSaveToFile)

        self.verticalLayout_5.setStretch(0, 2)
        self.verticalLayout_5.setStretch(1, 1)

        self.verticalLayout_6.addLayout(self.verticalLayout_5)

        self.verticalLayout_6.setStretch(2, 1)

        self.horizontalLayout.addWidget(self.frRight)

        self.horizontalLayout.setStretch(0, 1)
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 1106, 22))
        self.menuFile = QMenu(self.menubar)
        self.menuFile.setObjectName(u"menuFile")
        self.menuSettings = QMenu(self.menubar)
        self.menuSettings.setObjectName(u"menuSettings")
        self.menuEdit = QMenu(self.menubar)
        self.menuEdit.setObjectName(u"menuEdit")
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.menubar.addAction(self.menuFile.menuAction())
        self.menubar.addAction(self.menuEdit.menuAction())
        self.menubar.addAction(self.menuSettings.menuAction())
        self.menuFile.addAction(self.actLoadFile)
        self.menuFile.addAction(self.actLoadFiles)
        self.menuFile.addSeparator()
        self.menuFile.addAction(self.actModeLoadAllSheets)
        self.menuFile.addSeparator()
        self.menuFile.addAction(self.actSaveToFile)
        self.menuFile.addSeparator()
        self.menuFile.addAction(self.actSaveDf)
        self.menuFile.addAction(self.actLoadDf)
        self.menuSettings.addAction(self.actShowSettings)
        self.menuEdit.addAction(self.actModeHandEdit)
        self.menuEdit.addAction(self.actEditRow)
        self.menuEdit.addAction(self.actInsertRowAbove)
        self.menuEdit.addAction(self.actInsertRowEnd)
        self.menuEdit.addSeparator()
        self.menuEdit.addAction(self.actDeleteSelected)
        self.menuEdit.addSeparator()
        self.menuEdit.addAction(self.actUnselect)
        self.menuEdit.addSeparator()
        self.menuEdit.addAction(self.actUndo)
        self.menuEdit.addAction(self.actRedo)

        self.retranslateUi(MainWindow)
        self.btnLoadFile.clicked.connect(self.actLoadFile.trigger)
        self.btnSaveToFile.clicked.connect(self.actSaveToFile.trigger)
        self.chbLoadAllSheets.toggled.connect(self.actModeLoadAllSheets.setChecked)
        self.actModeLoadAllSheets.toggled.connect(self.chbLoadAllSheets.setChecked)
        self.btnUnselect.clicked.connect(self.actUnselect.trigger)
        self.btnDeleteSelected.clicked.connect(self.actDeleteSelected.trigger)

        self.tabData.setCurrentIndex(0)
        self.tabInfo.setCurrentIndex(0)
        self.btnSaveToFile.setDefault(False)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"CleaningData - ETL", None))
        self.actLoadFile.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u043e\u0434\u0438\u043d \u0444\u0430\u0439\u043b", None))
        self.actLoadFiles.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u043d\u0435\u0441\u043a\u043e\u043b\u044c\u043a\u043e \u0444\u0430\u0439\u043b\u043e\u0432", None))
        self.actShowSettings.setText(QCoreApplication.translate("MainWindow", u"\u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0438", None))
        self.actEditRow.setText(QCoreApplication.translate("MainWindow", u"\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0443", None))
        self.actUndo.setText(QCoreApplication.translate("MainWindow", u"\u041e\u0442\u043c\u0435\u043d\u0438\u0442\u044c", None))
#if QT_CONFIG(shortcut)
        self.actUndo.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+Z", None))
#endif // QT_CONFIG(shortcut)
        self.actRedo.setText(QCoreApplication.translate("MainWindow", u"\u041f\u043e\u0432\u0442\u043e\u0440\u0438\u0442\u044c", None))
#if QT_CONFIG(shortcut)
        self.actRedo.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+Y", None))
#endif // QT_CONFIG(shortcut)
        self.actSaveToFile.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u0432 \u0444\u0430\u0439\u043b", None))
#if QT_CONFIG(shortcut)
        self.actSaveToFile.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+S", None))
#endif // QT_CONFIG(shortcut)
        self.actModeHandEdit.setText(QCoreApplication.translate("MainWindow", u"\u0412\u043a\u043b\u044e\u0447\u0438\u0442\u044c \u0440\u0435\u0436\u0438\u043c \u0440\u0443\u0447\u043d\u043e\u0433\u043e \u0440\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u044f", None))
        self.actModeLoadAllSheets.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0436\u0430\u0442\u044c \u0432\u0441\u0435 \u043b\u0438\u0441\u0442\u044b Excel", None))
        self.actInsertRowAbove.setText(QCoreApplication.translate("MainWindow", u"\u0412\u0441\u0442\u0430\u0432\u0438\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0443 \u0432\u044b\u0448\u0435 \u0442\u0435\u043a\u0443\u0449\u0435\u0439", None))
        self.actInsertRowEnd.setText(QCoreApplication.translate("MainWindow", u"\u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0443 \u0432 \u043a\u043e\u043d\u0435\u0446 \u0442\u0430\u0431\u043b\u0438\u0446\u044b", None))
        self.actSaveDf.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u0442\u0430\u0431\u043b\u0438\u0446\u0443 \u0432 \u043f\u0430\u043c\u044f\u0442\u044c", None))
        self.actLoadDf.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u0442\u0430\u0431\u043b\u0438\u0446\u0443 \u0438\u0437 \u043f\u0430\u043c\u044f\u0442\u0438", None))
        self.actUnselect.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043d\u044f\u0442\u044c \u0432\u044b\u0434\u0435\u043b\u0435\u043d\u0438\u0435", None))
#if QT_CONFIG(shortcut)
        self.actUnselect.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+U", None))
#endif // QT_CONFIG(shortcut)
        self.actDeleteSelected.setText(QCoreApplication.translate("MainWindow", u"\u0423\u0434\u0430\u043b\u0438\u0442\u044c \u0432\u044b\u0434\u0435\u043b\u0435\u043d\u043d\u043e\u0435", None))
#if QT_CONFIG(shortcut)
        self.actDeleteSelected.setShortcut(QCoreApplication.translate("MainWindow", u"Del", None))
#endif // QT_CONFIG(shortcut)
        self.label_6.setText(QCoreApplication.translate("MainWindow", u"<html><head/><body><p><span style=\" font-weight:700; color:#00aa00;\">\u0418\u0441\u0445\u043e\u0434\u043d\u044b\u0435 \u0434\u0430\u043d\u043d\u044b\u0435</span></p></body></html>", None))
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0431\u0435\u0440\u0438\u0442\u0435 \u0442\u0438\u043f \u0444\u0430\u0439\u043b\u0430", None))
        self.cbFileType.setItemText(0, QCoreApplication.translate("MainWindow", u"Excel", None))
        self.cbFileType.setItemText(1, QCoreApplication.translate("MainWindow", u"CSV", None))
        self.cbFileType.setItemText(2, QCoreApplication.translate("MainWindow", u"ODS", None))

        self.label.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0443\u0442\u044c", None))
        self.btnLoadFile.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u0444\u0430\u0439\u043b", None))
        self.btnLoadFiles.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u0444\u0430\u0439\u043b\u044b", None))
        self.chbLoadAllSheets.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0436\u0430\u0442\u044c \u0432\u0441\u0435 \u043b\u0438\u0441\u0442\u044b Excel", None))
        self.cbSelectMode.setItemText(0, QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0434\u0435\u043b\u044f\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0438", None))
        self.cbSelectMode.setItemText(1, QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0434\u0435\u043b\u044f\u0442\u044c \u043a\u043e\u043b\u043e\u043d\u043a\u0438", None))
        self.cbSelectMode.setItemText(2, QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0434\u0435\u043b\u044f\u0442\u044c \u044f\u0447\u0435\u0439\u043a\u0438", None))
        self.cbSelectMode.setItemText(3, QCoreApplication.translate("MainWindow", u"\u041d\u0438\u0447\u0435\u0433\u043e \u043d\u0435 \u0432\u044b\u0434\u0435\u043b\u044f\u0442\u044c", None))

        self.btnUnselect.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043d\u044f\u0442\u044c \u0432\u044b\u0434\u0435\u043b\u0435\u043d\u0438\u0435", None))
        self.btnDeleteSelected.setText(QCoreApplication.translate("MainWindow", u"\u0423\u0434\u0430\u043b\u0438\u0442\u044c \u0432\u044b\u0434\u0435\u043b\u0435\u043d\u043d\u043e\u0435", None))
        self.chbApplyAll.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0440\u0438\u043c\u0435\u043d\u044f\u0442\u044c \u043a\u043e \u0432\u0441\u0435\u043c \u0432\u043a\u043b\u0430\u0434\u043a\u0430\u043c", None))
#if QT_CONFIG(tooltip)
        self.tabData.setToolTip(QCoreApplication.translate("MainWindow", u"<html><head/><body><p><br/></p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.tabData.setTabText(self.tabData.indexOf(self.tab), QCoreApplication.translate("MainWindow", u"\u0417\u0434\u0435\u0441\u044c \u0431\u0443\u0434\u0443\u0442 \u0434\u0430\u043d\u043d\u044b\u0435", None))
        self.label_8.setText(QCoreApplication.translate("MainWindow", u"<html><head/><body><p><span style=\" font-weight:700; color:#00aa00;\">  \u0418\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u044f \u043e \u0444\u0430\u0439\u043b\u0435</span></p></body></html>", None))
        self.ptxtFileInfo.setPlainText(QCoreApplication.translate("MainWindow", u"ptxtFileInfo", None))
        self.lbMacros.setText(QCoreApplication.translate("MainWindow", u"<html><head/><body><p><span style=\" font-weight:700;\">lbMacros</span></p></body></html>", None))
        self.lbRowCount.setText(QCoreApplication.translate("MainWindow", u"\u041a\u043e\u043b\u0438\u0447\u0435\u0441\u0442\u0432\u043e \u0441\u0442\u0440\u043e\u043a:", None))
        self.lbColumnCount.setText(QCoreApplication.translate("MainWindow", u"\u041a\u043e\u043b\u0438\u0447\u0435\u0441\u0442\u0432\u043e \u043a\u043e\u043b\u043e\u043d\u043e\u043a:", None))
        self.tabInfo.setTabText(self.tabInfo.indexOf(self.tab_1), QCoreApplication.translate("MainWindow", u"\u0417\u0434\u0435\u0441\u044c \u0431\u0443\u0434\u0435\u0442 \u0438\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u044f", None))
        self.label_3.setText(QCoreApplication.translate("MainWindow", u"<html><head/><body><p><span style=\" font-weight:700; color:#00aa00;\">\u0422\u0440\u0430\u043d\u0441\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u044f \u0434\u0430\u043d\u043d\u044b\u0445</span></p></body></html>", None))
        self.ptxtTransformInstruction.setPlainText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0431\u0435\u0440\u0438\u0442\u0435 \u0434\u0435\u0439\u0441\u0442\u0432\u0438\u0435 \u0432 \u0432\u044b\u043f\u0430\u0434\u0430\u044e\u0449\u0435\u043c \u0441\u043f\u0438\u0441\u043a\u0435.", None))
        self.cbChooseTransform.setItemText(0, "")
        self.cbChooseTransform.setItemText(1, QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0434\u0435\u043b\u0438\u0442\u044c \u043a\u0430\u0442\u0435\u0433\u043e\u0440\u0438\u0438", None))

        self.btnApplyTransform.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0440\u0438\u043c\u0435\u043d\u0438\u0442\u044c \u043a \u0442\u0430\u0431\u043b\u0438\u0446\u0435", None))
        self.btnSaveToFile.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u0432 \u0444\u0430\u0439\u043b", None))
        self.menuFile.setTitle(QCoreApplication.translate("MainWindow", u"\u0424\u0430\u0439\u043b", None))
        self.menuSettings.setTitle(QCoreApplication.translate("MainWindow", u"\u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0438", None))
        self.menuEdit.setTitle(QCoreApplication.translate("MainWindow", u"\u041f\u0440\u0430\u0432\u043a\u0430", None))
    # retranslateUi

