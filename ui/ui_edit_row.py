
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
    QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
    QPushButton, QScrollArea, QSizePolicy, QSplitter,
    QVBoxLayout, QWidget)

from core.custom_widgets import ListViewTextDrag

class Ui_DialogEditRow:
    def setupUi(self, DialogEditRow):
        if not DialogEditRow.objectName():
            DialogEditRow.setObjectName("DialogEditRow")
        DialogEditRow.resize(883, 526)
        self.verticalLayout = QVBoxLayout(DialogEditRow)
        self.verticalLayout.setObjectName("verticalLayout")
        self.frBadLine = QFrame(DialogEditRow)
        self.frBadLine.setObjectName("frBadLine")
        self.frBadLine.setFrameShape(QFrame.Shape.StyledPanel)
        self.frBadLine.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_5 = QHBoxLayout(self.frBadLine)
        self.horizontalLayout_5.setObjectName("horizontalLayout_5")
        self.horizontalLayout_5.setContentsMargins(0, 0, 0, 0)
        self.horizontalLayout_9 = QHBoxLayout()
        self.horizontalLayout_9.setObjectName("horizontalLayout_9")
        self.lbBadLineCaption = QLabel(self.frBadLine)
        self.lbBadLineCaption.setObjectName("lbBadLineCaption")

        self.horizontalLayout_9.addWidget(self.lbBadLineCaption)

        self.leBadLine = QLineEdit(self.frBadLine)
        self.leBadLine.setObjectName("leBadLine")
        self.leBadLine.setReadOnly(True)

        self.horizontalLayout_9.addWidget(self.leBadLine)

        self.btnPrevious = QPushButton(self.frBadLine)
        self.btnPrevious.setObjectName("btnPrevious")
        self.btnPrevious.setEnabled(False)
        self.btnPrevious.setMinimumSize(QSize(30, 0))
        self.btnPrevious.setMaximumSize(QSize(30, 16777215))

        self.horizontalLayout_9.addWidget(self.btnPrevious)

        self.btnNext = QPushButton(self.frBadLine)
        self.btnNext.setObjectName("btnNext")
        self.btnNext.setEnabled(False)
        self.btnNext.setMinimumSize(QSize(30, 0))
        self.btnNext.setMaximumSize(QSize(30, 16777215))

        self.horizontalLayout_9.addWidget(self.btnNext)


        self.horizontalLayout_5.addLayout(self.horizontalLayout_9)


        self.verticalLayout.addWidget(self.frBadLine)

        self.frCenter = QFrame(DialogEditRow)
        self.frCenter.setObjectName("frCenter")
        self.frCenter.setStyleSheet("/* \u0417\u0430\u0434\u0430\u0435\u043c \u044d\u0444\u0444\u0435\u043a\u0442 \u0443\u0433\u043b\u0443\u0431\u043b\u0435\u043d\u0438\u044f \u0434\u043b\u044f \u0441\u0430\u043c\u043e\u0439 \u043f\u0430\u043d\u0435\u043b\u0438 \u0432\u0438\u0434\u0436\u0435\u0442\u0430 */\n"
"QTabWidget::pane {\n"
"    border: 1px solid #7a7a7a;        /* \u0422\u0435\u043c\u043d\u0430\u044f \u0432\u0435\u0440\u0445\u043d\u044f\u044f/\u043b\u0435\u0432\u0430\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 */\n"
"    border-bottom: 1px solid #ffffff; /* \u0421\u0432\u0435\u0442\u043b\u0430\u044f \u043d\u0438\u0436\u043d\u044f\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 (\u0431\u043b\u0438\u043a) */\n"
"    border-right: 1px solid #ffffff;  /* \u0421\u0432\u0435\u0442\u043b\u0430\u044f \u043f\u0440\u0430\u0432\u0430\u044f \u0433\u0440\u0430\u043d\u0438\u0446\u0430 (\u0431\u043b\u0438\u043a) */\n"
"    background-color: #f0f0f0;        /* \u0426\u0432\u0435\u0442 \u0444\u043e\u043d\u0430 \u0432\u043d\u0443\u0442\u0440\u0438 \u043f"
                        "\u0430\u043d\u0435\u043b\u0438 */\n"
"}")
        self.frCenter.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCenter.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout = QHBoxLayout(self.frCenter)
        self.horizontalLayout.setObjectName("horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.splitter = QSplitter(self.frCenter)
        self.splitter.setObjectName("splitter")
        self.splitter.setOrientation(Qt.Orientation.Horizontal)
        self.frLeft = QFrame(self.splitter)
        self.frLeft.setObjectName("frLeft")
        self.frLeft.setFrameShape(QFrame.Shape.StyledPanel)
        self.frLeft.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_2 = QVBoxLayout(self.frLeft)
        self.verticalLayout_2.setObjectName("verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.frCaptionLeft = QFrame(self.frLeft)
        self.frCaptionLeft.setObjectName("frCaptionLeft")
        self.frCaptionLeft.setMinimumSize(QSize(0, 0))
        self.frCaptionLeft.setMaximumSize(QSize(16777215, 70))
        self.frCaptionLeft.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCaptionLeft.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_4 = QVBoxLayout(self.frCaptionLeft)
        self.verticalLayout_4.setObjectName("verticalLayout_4")
        self.ptxtCaptionLeft = QPlainTextEdit(self.frCaptionLeft)
        self.ptxtCaptionLeft.setObjectName("ptxtCaptionLeft")
        self.ptxtCaptionLeft.setMinimumSize(QSize(0, 70))
        self.ptxtCaptionLeft.setMaximumSize(QSize(16777215, 80))
        self.ptxtCaptionLeft.setStyleSheet("background-color: transparent; border: none")
        self.ptxtCaptionLeft.setReadOnly(True)

        self.verticalLayout_4.addWidget(self.ptxtCaptionLeft)


        self.verticalLayout_2.addWidget(self.frCaptionLeft)

        self.frListView = QFrame(self.frLeft)
        self.frListView.setObjectName("frListView")
        self.frListView.setStyleSheet("")
        self.frListView.setFrameShape(QFrame.Shape.StyledPanel)
        self.frListView.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_4 = QHBoxLayout(self.frListView)
        self.horizontalLayout_4.setObjectName("horizontalLayout_4")
        self.horizontalLayout_4.setContentsMargins(0, 0, 0, 0)
        self.lstvSourceData = ListViewTextDrag(self.frListView)
        self.lstvSourceData.setObjectName("lstvSourceData")
        self.lstvSourceData.setAcceptDrops(False)
        self.lstvSourceData.setDragEnabled(True)
        self.lstvSourceData.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)

        self.horizontalLayout_4.addWidget(self.lstvSourceData)


        self.verticalLayout_2.addWidget(self.frListView)

        self.frame_4 = QFrame(self.frLeft)
        self.frame_4.setObjectName("frame_4")
        self.frame_4.setMinimumSize(QSize(0, 35))
        self.frame_4.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_4.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_13 = QHBoxLayout(self.frame_4)
        self.horizontalLayout_13.setObjectName("horizontalLayout_13")
        self.horizontalLayout_12 = QHBoxLayout()
        self.horizontalLayout_12.setObjectName("horizontalLayout_12")
        self.btnLoadSource = QPushButton(self.frame_4)
        self.btnLoadSource.setObjectName("btnLoadSource")
        self.btnLoadSource.setMinimumSize(QSize(0, 0))
        self.btnLoadSource.setMaximumSize(QSize(16777215, 16777215))

        self.horizontalLayout_12.addWidget(self.btnLoadSource)


        self.horizontalLayout_13.addLayout(self.horizontalLayout_12)


        self.verticalLayout_2.addWidget(self.frame_4)

        self.verticalLayout_2.setStretch(1, 1)
        self.splitter.addWidget(self.frLeft)
        self.line = QFrame(self.splitter)
        self.line.setObjectName("line")
        self.line.setFrameShape(QFrame.Shape.VLine)
        self.line.setFrameShadow(QFrame.Shadow.Sunken)
        self.splitter.addWidget(self.line)
        self.frRight = QFrame(self.splitter)
        self.frRight.setObjectName("frRight")
        self.frRight.setFrameShape(QFrame.Shape.StyledPanel)
        self.frRight.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout_3 = QVBoxLayout(self.frRight)
        self.verticalLayout_3.setObjectName("verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.frCaptionRight = QFrame(self.frRight)
        self.frCaptionRight.setObjectName("frCaptionRight")
        self.frCaptionRight.setMinimumSize(QSize(0, 0))
        self.frCaptionRight.setMaximumSize(QSize(16777214, 70))
        self.frCaptionRight.setFrameShape(QFrame.Shape.StyledPanel)
        self.frCaptionRight.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_6 = QHBoxLayout(self.frCaptionRight)
        self.horizontalLayout_6.setObjectName("horizontalLayout_6")
        self.horizontalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.ptxtCaptionRight = QPlainTextEdit(self.frCaptionRight)
        self.ptxtCaptionRight.setObjectName("ptxtCaptionRight")
        self.ptxtCaptionRight.setMinimumSize(QSize(0, 0))
        self.ptxtCaptionRight.setStyleSheet("background-color: transparent; border: none")
        self.ptxtCaptionRight.setReadOnly(True)

        self.horizontalLayout_6.addWidget(self.ptxtCaptionRight)


        self.verticalLayout_3.addWidget(self.frCaptionRight)

        self.scrollArea = QScrollArea(self.frRight)
        self.scrollArea.setObjectName("scrollArea")
        self.scrollArea.setWidgetResizable(True)
        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName("scrollAreaWidgetContents")
        self.scrollAreaWidgetContents.setGeometry(QRect(0, 0, 542, 294))
        self.verticalLayout_5 = QVBoxLayout(self.scrollAreaWidgetContents)
        self.verticalLayout_5.setObjectName("verticalLayout_5")
        self.LayoutRight = QVBoxLayout()
        self.LayoutRight.setObjectName("LayoutRight")

        self.verticalLayout_5.addLayout(self.LayoutRight)

        self.scrollArea.setWidget(self.scrollAreaWidgetContents)

        self.verticalLayout_3.addWidget(self.scrollArea)

        self.frame = QFrame(self.frRight)
        self.frame.setObjectName("frame")
        self.frame.setMinimumSize(QSize(0, 35))
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_11 = QHBoxLayout(self.frame)
        self.horizontalLayout_11.setObjectName("horizontalLayout_11")
        self.horizontalLayout_10 = QHBoxLayout()
        self.horizontalLayout_10.setObjectName("horizontalLayout_10")
        self.btnClearAll = QPushButton(self.frame)
        self.btnClearAll.setObjectName("btnClearAll")

        self.horizontalLayout_10.addWidget(self.btnClearAll)

        self.btnClearEdits = QPushButton(self.frame)
        self.btnClearEdits.setObjectName("btnClearEdits")

        self.horizontalLayout_10.addWidget(self.btnClearEdits)

        self.btnRecordTemplate = QPushButton(self.frame)
        self.btnRecordTemplate.setObjectName("btnRecordTemplate")
        self.btnRecordTemplate.setStyleSheet("QPushButton:checked {\n"
"    background-color: #d8e6ff;\n"
"    border: 1px solid #2b7de9;\n"
"}")
        self.btnRecordTemplate.setCheckable(True)

        self.horizontalLayout_10.addWidget(self.btnRecordTemplate)

        self.btnApplyTemplate = QPushButton(self.frame)
        self.btnApplyTemplate.setObjectName("btnApplyTemplate")

        self.horizontalLayout_10.addWidget(self.btnApplyTemplate)


        self.horizontalLayout_11.addLayout(self.horizontalLayout_10)


        self.verticalLayout_3.addWidget(self.frame)

        self.verticalLayout_3.setStretch(1, 1)
        self.splitter.addWidget(self.frRight)

        self.horizontalLayout.addWidget(self.splitter)


        self.verticalLayout.addWidget(self.frCenter)

        self.frBottom = QFrame(DialogEditRow)
        self.frBottom.setObjectName("frBottom")
        self.frBottom.setMinimumSize(QSize(0, 40))
        self.frBottom.setFrameShape(QFrame.Shape.StyledPanel)
        self.frBottom.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_2 = QHBoxLayout(self.frBottom)
        self.horizontalLayout_2.setObjectName("horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.frButtonLoad = QFrame(self.frBottom)
        self.frButtonLoad.setObjectName("frButtonLoad")
        self.frButtonLoad.setFrameShape(QFrame.Shape.StyledPanel)
        self.frButtonLoad.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_7 = QHBoxLayout(self.frButtonLoad)
        self.horizontalLayout_7.setObjectName("horizontalLayout_7")
        self.horizontalLayout_7.setContentsMargins(0, 0, 0, 0)
        self.frame_2 = QFrame(self.frButtonLoad)
        self.frame_2.setObjectName("frame_2")
        self.frame_2.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_2.setFrameShadow(QFrame.Shadow.Raised)
        self.frame_3 = QFrame(self.frame_2)
        self.frame_3.setObjectName("frame_3")
        self.frame_3.setGeometry(QRect(0, 0, 291, 42))
        self.frame_3.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame_3.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_8 = QHBoxLayout(self.frame_3)
        self.horizontalLayout_8.setObjectName("horizontalLayout_8")
        self.horizontalLayout_8.setContentsMargins(9, 0, 0, 0)

        self.horizontalLayout_7.addWidget(self.frame_2)

        self.horizontalLayout_7.setStretch(0, 1)

        self.horizontalLayout_2.addWidget(self.frButtonLoad)

        self.frOkCancel = QFrame(self.frBottom)
        self.frOkCancel.setObjectName("frOkCancel")
        self.frOkCancel.setFrameShape(QFrame.Shape.StyledPanel)
        self.frOkCancel.setFrameShadow(QFrame.Shadow.Raised)
        self.horizontalLayout_3 = QHBoxLayout(self.frOkCancel)
        self.horizontalLayout_3.setObjectName("horizontalLayout_3")
        self.horizontalLayout_3.setContentsMargins(0, 0, 0, 0)
        self.btnOK = QPushButton(self.frOkCancel)
        self.btnOK.setObjectName("btnOK")

        self.horizontalLayout_3.addWidget(self.btnOK)

        self.btnCancel = QPushButton(self.frOkCancel)
        self.btnCancel.setObjectName("btnCancel")

        self.horizontalLayout_3.addWidget(self.btnCancel)


        self.horizontalLayout_2.addWidget(self.frOkCancel)

        self.horizontalLayout_2.setStretch(0, 1)

        self.verticalLayout.addWidget(self.frBottom)

        self.verticalLayout.setStretch(1, 1)

        self.retranslateUi(DialogEditRow)

        self.btnOK.setDefault(True)


        QMetaObject.connectSlotsByName(DialogEditRow)
    # setupUi

    def retranslateUi(self, DialogEditRow):
        DialogEditRow.setWindowTitle(QCoreApplication.translate("DialogEditRow", "\u0420\u0435\u0434\u0430\u043a\u0442\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435 \u0441\u0442\u0440\u043e\u043a\u0438", None))
        self.lbBadLineCaption.setText(QCoreApplication.translate("DialogEditRow", "\u0411\u0438\u0442\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430", None))
#if QT_CONFIG(tooltip)
        self.btnPrevious.setToolTip(QCoreApplication.translate("DialogEditRow", "\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u0438 \u043f\u0435\u0440\u0435\u0439\u0442\u0438 \u043a \u043f\u0440\u0435\u0434\u044b\u0434\u0443\u0449\u0435\u0439", None))
#endif // QT_CONFIG(tooltip)
        self.btnPrevious.setText(QCoreApplication.translate("DialogEditRow", "<<", None))
#if QT_CONFIG(tooltip)
        self.btnNext.setToolTip(QCoreApplication.translate("DialogEditRow", "\u0421\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u0438 \u043f\u0435\u0440\u0435\u0439\u0442\u0438 \u043a \u0441\u043b\u0435\u0434\u0443\u044e\u0449\u0435\u0439", None))
#endif // QT_CONFIG(tooltip)
        self.btnNext.setText(QCoreApplication.translate("DialogEditRow", ">>", None))
        self.ptxtCaptionLeft.setPlainText(QCoreApplication.translate("DialogEditRow", "\u0412 \u0441\u043f\u0438\u0441\u043a\u0435 \u043f\u0440\u0438\u0432\u0435\u0434\u0435\u043d\u044b \u0437\u043d\u0430\u0447\u0435\u043d\u0438\u044f \u0438\u0437 \u0441\u0442\u0440\u043e\u043a\u0438. \u0412\u044b\u0434\u0435\u043b\u0438\u0442\u0435 \u0438 \u043f\u0435\u0440\u0435\u0442\u0430\u0449\u0438\u0442\u0435 \u043d\u0430 \u043f\u043e\u043b\u0435 \u0441\u043f\u0440\u0430\u0432\u0430, \u0441\u043e\u043e\u0442\u0432\u0435\u0442\u0441\u0442\u0432\u0443\u044e\u0449\u0435\u0435 \u043d\u0443\u0436\u043d\u043e\u0439 \u043a\u043e\u043b\u043e\u043d\u043a\u0435.", None))
        self.btnLoadSource.setText(QCoreApplication.translate("DialogEditRow", "\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u0432 \u0441\u043f\u0438\u0441\u043e\u043a \u043f\u0435\u0440\u0432\u043e\u043d\u0430\u0447\u0430\u043b\u044c\u043d\u044b\u0439 \u0432\u0430\u0440\u0438\u0430\u043d\u0442", None))
        self.ptxtCaptionRight.setPlainText(QCoreApplication.translate("DialogEditRow", "\u0414\u043b\u044f \u043f\u0435\u0440\u0435\u0441\u0442\u0430\u043d\u043e\u0432\u043a\u0438 \u0438\u043b\u0438 \u0432\u043e\u0441\u0441\u0442\u0430\u043d\u043e\u0432\u043b\u0435\u043d\u0438\u044f \u0437\u043d\u0430\u0447\u0435\u043d\u0438\u0439 \u044f\u0447\u0435\u0435\u043a \u0438\u0441\u043f\u043e\u043b\u044c\u0437\u0443\u0439\u0442\u0435 \u0441\u043f\u0438\u0441\u043e\u043a \u0441\u043b\u0435\u0432\u0430.", None))
#if QT_CONFIG(tooltip)
        self.btnClearAll.setToolTip(QCoreApplication.translate("DialogEditRow", "\u041e\u0447\u0438\u0441\u0442\u0438\u0442\u044c \u0432\u0441\u0435 \u0440\u0430\u043d\u0435\u0435 \u0438\u0441\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u043d\u044b\u0435 \u0441\u0442\u0440\u043e\u043a\u0438", None))
#endif // QT_CONFIG(tooltip)
        self.btnClearAll.setText(QCoreApplication.translate("DialogEditRow", "\u041e\u0447\u0438\u0441\u0442\u0438\u0442\u044c \u0432\u0441\u0435", None))
#if QT_CONFIG(tooltip)
        self.btnClearEdits.setToolTip(QCoreApplication.translate("DialogEditRow", "\u041e\u0447\u0438\u0441\u0442\u0438\u0442\u044c \u0432\u0441\u0435 \u043f\u043e\u043b\u044f \u0432\u0432\u043e\u0434\u0430 \u0434\u043b\u044f \u0442\u0435\u043a\u0443\u0449\u0435\u0439 \u0441\u0442\u0440\u043e\u043a\u0438", None))
#endif // QT_CONFIG(tooltip)
        self.btnClearEdits.setText(QCoreApplication.translate("DialogEditRow", "\u041e\u0447\u0438\u0441\u0442\u0438\u0442\u044c \u043f\u043e\u043b\u044f \u0432\u0432\u043e\u0434\u0430", None))
        self.btnRecordTemplate.setText(QCoreApplication.translate("DialogEditRow", "\u041d\u0430\u0447\u0430\u0442\u044c \u0437\u0430\u043f\u0438\u0441\u044c \u0448\u0430\u0431\u043b\u043e\u043d\u0430", None))
#if QT_CONFIG(tooltip)
        self.btnApplyTemplate.setToolTip(QCoreApplication.translate("DialogEditRow", "\u041f\u0440\u0438\u043c\u0435\u043d\u0438\u0442\u044c \u0448\u0430\u0431\u043b\u043e\u043d \u0434\u043b\u044f \u043d\u0435\u0438\u0441\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u043d\u044b\u0445 \u0441\u0442\u0440\u043e\u043a", None))
#endif // QT_CONFIG(tooltip)
        self.btnApplyTemplate.setText(QCoreApplication.translate("DialogEditRow", "\u041f\u0440\u0438\u043c\u0435\u043d\u0438\u0442\u044c \u0448\u0430\u0431\u043b\u043e\u043d", None))
        self.btnOK.setText(QCoreApplication.translate("DialogEditRow", "OK", None))
        self.btnCancel.setText(QCoreApplication.translate("DialogEditRow", "\u041e\u0442\u043c\u0435\u043d\u0430", None))
    # retranslateUi

