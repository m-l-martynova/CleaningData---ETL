import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from cleaning_excel import ExcelToPandas
from main_contr import MainController
import pandas as pd
#from ui_main import Ui_MainWindow

def main():
    app = QApplication(sys.argv)
    model = ExcelToPandas(pd.DataFrame())
    main_contr = MainController(model)
    main_contr.view.showMaximized()
    sys.exit((app.exec()))

if __name__ == "__main__":
    main()