import pandas as pd
import os
import threading
import sys
from PySide6.QtWidgets import QApplication
from data_to_pandas import DataToPandas
from main_contr import MainController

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
  exit_code = my_app.run()
  # Проверяем, остались ли в программе работающие фоновые потоки (кроме главного)
  has_active_workers = any(
                            t.is_alive() and t is not threading.main_thread()
                            for t in threading.enumerate()
                            )
  if has_active_workers:
    # Мгновенно завершаем процесс на уровне ОС
    os._exit(exit_code)

  sys.exit(exit_code)

if __name__ == "__main__":
    main()
