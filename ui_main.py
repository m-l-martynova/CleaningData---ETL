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
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFrame,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QMainWindow, QMenu, QMenuBar, QPlainTextEdit,
    QProgressBar, QPushButton, QSizePolicy, QTabWidget,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1106, 695)
        self.actSelectRows = QAction(MainWindow)
        self.actSelectRows.setObjectName(u"actSelectRows")
        self.actSelectRows.setMenuRole(QAction.MenuRole.NoRole)
        self.actChoiceFile = QAction(MainWindow)
        self.actChoiceFile.setObjectName(u"actChoiceFile")
        self.actChoiceFiles = QAction(MainWindow)
        self.actChoiceFiles.setObjectName(u"actChoiceFiles")
        self.actShowSettings = QAction(MainWindow)
        self.actShowSettings.setObjectName(u"actShowSettings")
        self.actEditRow = QAction(MainWindow)
        self.actEditRow.setObjectName(u"actEditRow")
        self.actEditRow.setMenuRole(QAction.MenuRole.NoRole)
        self.actUndo = QAction(MainWindow)
        self.actUndo.setObjectName(u"actUndo")
        self.actUndo.setMenuRole(QAction.MenuRole.NoRole)
        self.actRedo = QAction(MainWindow)
        self.actRedo.setObjectName(u"actRedo")
        self.actRedo.setMenuRole(QAction.MenuRole.NoRole)
        self.actSave = QAction(MainWindow)
        self.actSave.setObjectName(u"actSave")
        self.actSave.setMenuRole(QAction.MenuRole.NoRole)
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

        self.btnChoiceFile = QPushButton(self.frWidgetsSourceData)
        self.btnChoiceFile.setObjectName(u"btnChoiceFile")
        self.btnChoiceFile.setMinimumSize(QSize(105, 0))
        self.btnChoiceFile.setMaximumSize(QSize(105, 16777215))

        self.horizontalLayout_2.addWidget(self.btnChoiceFile)

        self.btnChoiceFiles = QPushButton(self.frWidgetsSourceData)
        self.btnChoiceFiles.setObjectName(u"btnChoiceFiles")
        self.btnChoiceFiles.setMinimumSize(QSize(105, 0))
        self.btnChoiceFiles.setMaximumSize(QSize(105, 16777215))

        self.horizontalLayout_2.addWidget(self.btnChoiceFiles)

        self.chbLoadAllSheets = QCheckBox(self.frWidgetsSourceData)
        self.chbLoadAllSheets.setObjectName(u"chbLoadAllSheets")
        self.chbLoadAllSheets.setChecked(True)

        self.horizontalLayout_2.addWidget(self.chbLoadAllSheets)

        self.frProgress = QFrame(self.frWidgetsSourceData)
        self.frProgress.setObjectName(u"frProgress")
        self.frProgress.setMinimumSize(QSize(100, 0))
        self.frProgress.setFrameShape(QFrame.Shape.StyledPanel)
        self.frProgress.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_6 = QHBoxLayout(self.frProgress)
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.horizontalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.progressBar = QProgressBar(self.frProgress)
        self.progressBar.setObjectName(u"progressBar")
        self.progressBar.setValue(24)

        self.horizontalLayout_6.addWidget(self.progressBar)


        self.horizontalLayout_2.addWidget(self.frProgress)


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
        self.comboBox = QComboBox(self.frDataButtons)
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.setObjectName(u"comboBox")
        self.comboBox.setMinimumSize(QSize(125, 0))

        self.horizontalLayout_3.addWidget(self.comboBox)

        self.pushButton = QPushButton(self.frDataButtons)
        self.pushButton.setObjectName(u"pushButton")
        self.pushButton.setMinimumSize(QSize(125, 0))

        self.horizontalLayout_3.addWidget(self.pushButton)

        self.pushButton_2 = QPushButton(self.frDataButtons)
        self.pushButton_2.setObjectName(u"pushButton_2")
        self.pushButton_2.setMinimumSize(QSize(125, 0))

        self.horizontalLayout_3.addWidget(self.pushButton_2)

        self.btnEditRow = QPushButton(self.frDataButtons)
        self.btnEditRow.setObjectName(u"btnEditRow")
        self.btnEditRow.setMinimumSize(QSize(125, 0))

        self.horizontalLayout_3.addWidget(self.btnEditRow)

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
        self.ptxtFileInfo.setMinimumSize(QSize(0, 40))
        self.ptxtFileInfo.setMaximumSize(QSize(16777215, 45))
        self.ptxtFileInfo.setStyleSheet(u"background-color: transparent; border: none;")

        self.verticalLayout_4.addWidget(self.ptxtFileInfo)

        self.tabInfo = QTabWidget(self.frRight)
        self.tabInfo.setObjectName(u"tabInfo")
        self.tabInfo.setMinimumSize(QSize(0, 80))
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

        self.label_3 = QLabel(self.frRight)
        self.label_3.setObjectName(u"label_3")
        self.label_3.setMargin(0)

        self.verticalLayout_4.addWidget(self.label_3)

        self.label_7 = QLabel(self.frRight)
        self.label_7.setObjectName(u"label_7")
        self.label_7.setMargin(0)

        self.verticalLayout_4.addWidget(self.label_7)

        self.chbSubtitleHorizont = QCheckBox(self.frRight)
        self.chbSubtitleHorizont.setObjectName(u"chbSubtitleHorizont")
        self.chbSubtitleHorizont.setMinimumSize(QSize(0, 0))

        self.verticalLayout_4.addWidget(self.chbSubtitleHorizont)

        self.label_5 = QLabel(self.frRight)
        self.label_5.setObjectName(u"label_5")
        self.label_5.setMargin(0)

        self.verticalLayout_4.addWidget(self.label_5)

        self.leSubtitleHorizont = QLineEdit(self.frRight)
        self.leSubtitleHorizont.setObjectName(u"leSubtitleHorizont")

        self.verticalLayout_4.addWidget(self.leSubtitleHorizont)

        self.chbSubtitleVert = QCheckBox(self.frRight)
        self.chbSubtitleVert.setObjectName(u"chbSubtitleVert")

        self.verticalLayout_4.addWidget(self.chbSubtitleVert)

        self.label_4 = QLabel(self.frRight)
        self.label_4.setObjectName(u"label_4")

        self.verticalLayout_4.addWidget(self.label_4)

        self.leSubtitleVert = QLineEdit(self.frRight)
        self.leSubtitleVert.setObjectName(u"leSubtitleVert")

        self.verticalLayout_4.addWidget(self.leSubtitleVert)


        self.verticalLayout_6.addLayout(self.verticalLayout_4)

        self.verticalLayout_5 = QVBoxLayout()
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.chbChangeColumnName = QCheckBox(self.frRight)
        self.chbChangeColumnName.setObjectName(u"chbChangeColumnName")

        self.verticalLayout_5.addWidget(self.chbChangeColumnName)

        self.tableWidget = QTableWidget(self.frRight)
        self.tableWidget.setObjectName(u"tableWidget")
        self.tableWidget.setColumnCount(0)

        self.verticalLayout_5.addWidget(self.tableWidget)

        self.btnSave = QPushButton(self.frRight)
        self.btnSave.setObjectName(u"btnSave")

        self.verticalLayout_5.addWidget(self.btnSave)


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

        self.menubar.addAction(self.menuFile.menuAction())
        self.menubar.addAction(self.menuSettings.menuAction())
        self.menubar.addAction(self.menuEdit.menuAction())
        self.menuFile.addAction(self.actChoiceFile)
        self.menuFile.addAction(self.actChoiceFiles)
        self.menuFile.addSeparator()
        self.menuFile.addAction(self.actSave)
        self.menuSettings.addAction(self.actShowSettings)
        self.menuEdit.addAction(self.actEditRow)
        self.menuEdit.addSeparator()
        self.menuEdit.addAction(self.actUndo)
        self.menuEdit.addAction(self.actRedo)

        self.retranslateUi(MainWindow)
        self.btnChoiceFile.clicked.connect(self.actChoiceFile.trigger)
        self.btnEditRow.clicked.connect(self.actEditRow.trigger)
        self.btnSave.clicked.connect(self.actSave.trigger)

        self.tabData.setCurrentIndex(0)
        self.tabInfo.setCurrentIndex(0)
        self.btnSave.setDefault(False)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"CleaningExcel - \u0438\u043c\u043f\u043e\u0440\u0442 \u0444\u0430\u0439\u043b\u043e\u0432 Excel \u0441 \u043f\u0440\u0435\u043e\u0431\u0440\u0430\u0437\u043e\u0432\u0430\u043d\u0438\u0435\u043c", None))
        self.actSelectRows.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0434\u0435\u043b\u0438\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0438", None))
        self.actChoiceFile.setText(QCoreApplication.translate("MainWindow", u"\u0418\u043c\u043f\u043e\u0440\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u043e\u0434\u0438\u043d \u0444\u0430\u0439\u043b", None))
        self.actChoiceFiles.setText(QCoreApplication.translate("MainWindow", u"\u0418\u043c\u043f\u043e\u0440\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u043d\u0435\u0441\u043a\u043e\u043b\u044c\u043a\u043e \u0444\u0430\u0439\u043b\u043e\u0432", None))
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
        self.actSave.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c", None))
#if QT_CONFIG(shortcut)
        self.actSave.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+S", None))
#endif // QT_CONFIG(shortcut)
        self.label_6.setText(QCoreApplication.translate("MainWindow", u"<html><head/><body><p><span style=\" font-weight:700; color:#00aa00;\">\u0418\u0441\u0445\u043e\u0434\u043d\u044b\u0435 \u0434\u0430\u043d\u043d\u044b\u0435</span></p></body></html>", None))
        self.label_2.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0431\u0435\u0440\u0438\u0442\u0435 \u0442\u0438\u043f \u0444\u0430\u0439\u043b\u0430", None))
        self.cbFileType.setItemText(0, QCoreApplication.translate("MainWindow", u"Excel", None))
        self.cbFileType.setItemText(1, QCoreApplication.translate("MainWindow", u"CSV", None))
        self.cbFileType.setItemText(2, QCoreApplication.translate("MainWindow", u"Ods", None))

        self.label.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0443\u0442\u044c", None))
        self.btnChoiceFile.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0431\u0435\u0440\u0438\u0442\u0435 \u0444\u0430\u0439\u043b", None))
        self.btnChoiceFiles.setText(QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0431\u0435\u0440\u0438\u0442\u0435 \u0444\u0430\u0439\u043b\u044b", None))
        self.chbLoadAllSheets.setText(QCoreApplication.translate("MainWindow", u"\u0417\u0430\u0433\u0440\u0443\u0436\u0430\u0442\u044c \u0432\u0441\u0435 \u043b\u0438\u0441\u0442\u044b", None))
        self.comboBox.setItemText(0, QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0434\u0435\u043b\u044f\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0438", None))
        self.comboBox.setItemText(1, QCoreApplication.translate("MainWindow", u"\u0412\u044b\u0434\u0435\u043b\u044f\u0442\u044c \u043a\u043e\u043b\u043e\u043d\u043a\u0438", None))

        self.pushButton.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043d\u044f\u0442\u044c \u0432\u044b\u0434\u0435\u043b\u0435\u043d\u0438\u0435", None))
        self.pushButton_2.setText(QCoreApplication.translate("MainWindow", u"\u0423\u0434\u0430\u043b\u0438\u0442\u044c \u0432\u044b\u0434\u0435\u043b\u0435\u043d\u043d\u043e\u0435", None))
        self.btnEditRow.setText(QCoreApplication.translate("MainWindow", u"\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u0441\u0442\u0440\u043e\u043a\u0443", None))
#if QT_CONFIG(tooltip)
        self.tabData.setToolTip(QCoreApplication.translate("MainWindow", u"<html><head/><body><p><br/></p></body></html>", None))
#endif // QT_CONFIG(tooltip)
        self.tabData.setTabText(self.tabData.indexOf(self.tab), "")
        self.label_8.setText(QCoreApplication.translate("MainWindow", u"<html><head/><body><p><span style=\" font-weight:700; color:#00aa00;\">  \u0418\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u044f \u043e \u0444\u0430\u0439\u043b\u0435</span></p></body></html>", None))
        self.ptxtFileInfo.setPlainText(QCoreApplication.translate("MainWindow", u"ptxtFileInfo", None))
        self.tabInfo.setTabText(self.tabInfo.indexOf(self.tab_1), "")
        self.label_3.setText(QCoreApplication.translate("MainWindow", u"<html><head/><body><p><span style=\" font-weight:700; color:#00aa00;\">\u041f\u0440\u0430\u0432\u0438\u043b\u0430 \u044d\u043a\u0441\u043f\u043e\u0440\u0442\u0430 \u0434\u0430\u043d\u043d\u044b\u0445</span></p></body></html>", None))
        self.label_7.setText(QCoreApplication.translate("MainWindow", u"   \u041f\u0440\u0435\u0432\u0440\u0430\u0449\u0435\u043d\u0438\u0435 \u043f\u043e\u0434\u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u043e\u0432 \u0432 \u0441\u0442\u043e\u043b\u0431\u0446\u044b", None))
        self.chbSubtitleHorizont.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0440\u0435\u0432\u0440\u0430\u0449\u0430\u0442\u044c \u0433\u043e\u0440\u0438\u0437\u043e\u043d\u0442\u0430\u043b\u044c\u043d\u044b\u0435 \u043f\u043e\u0434\u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438", None))
        self.label_5.setText(QCoreApplication.translate("MainWindow", u"   \u041d\u0430\u0437\u0432\u0430\u043d\u0438\u0435 \u0441\u0442\u043e\u043b\u0431\u0446\u0430 \u0434\u043b\u044f \u0433\u043e\u0440\u0438\u0437\u043e\u043d\u0442\u0430\u043b\u044c\u043d\u043e\u0433\u043e \u043f\u043e\u0434\u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u043e\u0432\u043a\u0430   ", None))
        self.chbSubtitleVert.setText(QCoreApplication.translate("MainWindow", u"\u041f\u0440\u0435\u0432\u0440\u0430\u0449\u0430\u0442\u044c \u0432\u0435\u0440\u0442\u0438\u043a\u0430\u043b\u044c\u043d\u044b\u0435 \u043f\u043e\u0434\u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u0438", None))
        self.label_4.setText(QCoreApplication.translate("MainWindow", u"   \u041d\u0430\u0437\u0432\u0430\u043d\u0438\u0435 \u0441\u0442\u043e\u043b\u0431\u0446\u0430 \u0434\u043b\u044f \u0432\u0435\u0440\u0442\u0438\u043a\u0430\u043b\u044c\u043d\u043e\u0433\u043e \u043f\u043e\u0434\u0437\u0430\u0433\u043e\u043b\u043e\u0432\u043a\u043e\u0432\u043a\u0430   ", None))
        self.chbChangeColumnName.setText(QCoreApplication.translate("MainWindow", u"\u0418\u0437\u043c\u0435\u043d\u044f\u0442\u044c \u043d\u0430\u0437\u0432\u0430\u043d\u0438\u0435 \u043a\u043e\u043b\u043e\u043d\u043e\u043a (\u043c\u043e\u0436\u043d\u043e \u043d\u0435 \u0432\u0441\u0435\u0445)", None))
        self.btnSave.setText(QCoreApplication.translate("MainWindow", u"\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c", None))
        self.menuFile.setTitle(QCoreApplication.translate("MainWindow", u"\u0424\u0430\u0439\u043b", None))
        self.menuSettings.setTitle(QCoreApplication.translate("MainWindow", u"\u041d\u0430\u0441\u0442\u0440\u043e\u0439\u043a\u0438", None))
        self.menuEdit.setTitle(QCoreApplication.translate("MainWindow", u"\u041f\u0440\u0430\u0432\u043a\u0430", None))
    # retranslateUi

