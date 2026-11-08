import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from data_to_pandas import DataToPandas
from main_contr import MainController
import pandas as pd

def main():
    app = QApplication(sys.argv)
    model = DataToPandas(pd.DataFrame())
    main_contr = MainController(model)
    main_contr.view.showMaximized()
    sys.exit((app.exec()))

if __name__ == "__main__":
    main()