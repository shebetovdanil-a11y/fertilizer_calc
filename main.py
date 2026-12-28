import os
import sys
from pathlib import Path

if os.name == 'nt':
    _qt_plugins = Path(sys.prefix) / 'Lib' / 'site-packages' / 'PyQt5' / 'Qt5' / 'plugins'
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(_qt_plugins / 'platforms')
    os.environ['QT_PLUGIN_PATH'] = str(_qt_plugins)

from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, QLabel)
from PyQt5.QtCore import Qt
from input_tab import InputTab
from chart_tab import ChartTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Учёт урожая')
        self.resize(800, 600)

        tabs = QTabWidget()
        tabs.addTab(InputTab(), 'Ввод данных')
        tabs.addTab(ChartTab(), 'Диаграмма')
        self.setCentralWidget(tabs)

        self.name_label = QLabel('Разработчик: Щебетов Даниил')
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setStyleSheet('font-weight: bold;')
        self.statusBar().addPermanentWidget(self.name_label)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())