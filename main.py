# main.py — главное окно приложения
import sys
import os
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget
from input_tab import InputTab
from chart_tab import ChartTab

if os.name == 'nt':
    _qt_plugins = Path(sys.prefix) / 'Lib' / 'site-packages' / 'PyQt5' / 'Qt5' / 'plugins'
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(_qt_plugins / 'platforms')
    os.environ['QT_PLUGIN_PATH'] = str(_qt_plugins)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Учёт урожая')
        self.resize(800, 600)
        tabs = QTabWidget()
        tabs.addTab(InputTab(), 'Ввод данных')   # вкладка 1
        tabs.addTab(ChartTab(), 'Диаграмма')     # вкладка 2
        self.setCentralWidget(tabs)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())