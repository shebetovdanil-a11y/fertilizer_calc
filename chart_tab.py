# chart_tab.py — вкладка «Диаграмма»
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QPushButton, QLabel)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from database import session, Record, CULTURES

# Значения прошлых лет для сравнения (из варианта)
PAST_VALUES = [
    (700, 'Позапрошлый год (700 ц)', 'orange'),
    (250, 'Прошлый год (250 ц)',     'red'),
]


class ChartTab(QWidget):                   # вкладка 2 — фильтры и диаграмма
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        flt = QHBoxLayout()

        self.f_culture = QComboBox()
        self.f_culture.addItem('Все')
        self.f_culture.addItems(CULTURES)

        self.f_year = QComboBox()
        self._reload_years()

        btn = QPushButton('График')
        btn.clicked.connect(self.draw)

        for w in (QLabel('Культура:'), self.f_culture,
                  QLabel('Год:'), self.f_year, btn):
            flt.addWidget(w)
        lay.addLayout(flt)

        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)
        lay.addWidget(self.canvas)

        # события мыши
        self.canvas.mpl_connect('button_press_event', self.on_click)   # клик по столбцу
        self.canvas.mpl_connect('motion_notify_event', self.on_move)   # курсор-«рука»

    def _reload_years(self):               # обновить список годов из БД
        years = sorted({r.year for r in session.query(Record).all()})
        self.f_year.clear()
        self.f_year.addItem('Все')
        for y in years:
            self.f_year.addItem(str(y))

    def draw(self):                        # построить диаграмму по фильтрам
        self._reload_years()
        q = session.query(Record)
        if self.f_culture.currentText() != 'Все':
            q = q.filter(Record.culture == self.f_culture.currentText())
        if self.f_year.currentText() != 'Все':
            q = q.filter(Record.year == int(self.f_year.currentText()))
        rows = q.order_by(Record.year, Record.culture).all()

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        if not rows:
            ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center')
        else:
            labels = [f'{r.culture}\n{r.year}' for r in rows]
            vals   = [r.total for r in rows]
            bars = ax.bar(range(len(vals)), vals, color='#4a90d9',
                          label='Текущие данные')
            ax.set_xticks(range(len(labels)))
            ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
            ax.set_ylabel('Потребность в N, ц')
            ax.set_title('Потребность в азотных удобрениях')
            ax.grid(axis='y', alpha=0.3)

            # сравнение с прошлыми годами — горизонтальные линии
            for y, lbl, color in PAST_VALUES:
                ax.axhline(y, color=color, linestyle='--', label=lbl)
            ax.legend(fontsize=8)

            self._bars, self._rows = bars, rows   # сохранить для кликов
        self.canvas.draw()

    def on_click(self, event):             # клик по столбцу — данные в заголовок окна
        if event.inaxes and hasattr(self, '_bars'):
            for bar, row in zip(self._bars, self._rows):
                if bar.contains(event)[0]:
                    self.window().setWindowTitle(   # ← главное окно, не вкладка
                        f'{row.culture} {row.year}: {row.total:.2f} ц'
                    )
                    break

    def on_move(self, event):              # курсор-«рука» над столбцом
        if event.inaxes and hasattr(self, '_bars'):
            over = any(bar.contains(event)[0] for bar in self._bars)
            self.canvas.setCursor(Qt.PointingHandCursor if over else Qt.ArrowCursor)