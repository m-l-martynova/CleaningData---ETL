import sys
from PySide6.QtWidgets import QApplication
from data_to_pandas import DataToPandas
from main_contr import MainController
import pandas as pd

class Application:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.model = DataToPandas(pd.DataFrame())
        # Контроллер привязан к self и будет жить, пока жив объект Application
        self.main_contr = MainController(self.model)

    def run(self):
        self.main_contr.view.showMaximized()
        return self.app.exec()

def main():
    my_app = Application()
    sys.exit(my_app.run())
    
if __name__ == "__main__":
    main()