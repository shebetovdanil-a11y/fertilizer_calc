# input_tab.py — вкладка «Ввод данных»
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QLineEdit, QPushButton, QLabel, QMessageBox)
from database import session, Record, CULTURES, NORMS, N_FRACTION


class InputTab(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)

        # --- ДОП. ЭЛЕМЕНТ: поиск по культуре (фильтрует список на лету) ---
        self.search = QLineEdit()
        self.search.setPlaceholderText('Поиск по культуре...')
        self.search.textChanged.connect(self._filter_cultures)
        row = QHBoxLayout()
        row.addWidget(QLabel('Поиск:'))
        row.addWidget(self.search)
        lay.addLayout(row)

        # --- поля ввода ---
        self.culture = QComboBox()
        self.culture.addItems(CULTURES)
        self.year = QLineEdit()
        self.year.setPlaceholderText('Год')
        self.area = QLineEdit()
        self.area.setPlaceholderText('Площадь, га')

        for lbl, w in [('Культура:', self.culture),
                       ('Год:', self.year),
                       ('Площадь:', self.area)]:
            r = QHBoxLayout()
            r.addWidget(QLabel(lbl))
            r.addWidget(w)
            lay.addLayout(r)

        # --- поля для результатов ---
        self.res_total       = QLabel('Общая потребность: —')
        self.res_main        = QLabel('Основное внесение: —')
        self.res_presowing   = QLabel('Припосевное: —')
        self.res_topdressing = QLabel('Подкормка: —')
        for w in (self.res_total, self.res_main,
                  self.res_presowing, self.res_topdressing):
            lay.addWidget(w)

        # --- кнопки ---
        b_total = QPushButton('Расчёт потребности'); b_total.clicked.connect(self.calc_total)
        b_main  = QPushButton('Основное внесение');  b_main.clicked.connect(self.calc_main)
        b_pre   = QPushButton('Припосевное');        b_pre.clicked.connect(self.calc_presowing)
        b_top   = QPushButton('Подкормка');          b_top.clicked.connect(self.calc_topdressing)
        b_save  = QPushButton('Сохранить в БД');     b_save.clicked.connect(self.save)

        row_btns = QHBoxLayout()
        for b in (b_total, b_main, b_pre, b_top, b_save):
            row_btns.addWidget(b)
        lay.addLayout(row_btns)
        lay.addStretch()

    # ---------- вспомогательные ----------
    def _filter_cultures(self, text):
        """Фильтрует выпадающий список по подстроке (без учёта регистра)."""
        text = text.lower().strip()
        current = self.culture.currentText()
        self.culture.blockSignals(True)   # не дёргаем сигналы при пересборке
        self.culture.clear()
        for c in CULTURES:
            if text in c.lower():
                self.culture.addItem(c)
        self.culture.blockSignals(False)
        idx = self.culture.findText(current)
        if idx >= 0:
            self.culture.setCurrentIndex(idx)

    def _calc_total_value(self):
        """Потребность = площадь × норма / 0.34. Возвращает None при ошибке."""
        try:
            area = float(self.area.text())
        except ValueError:
            return None
        if area <= 0:
            return None
        culture = self.culture.currentText()
        if culture not in NORMS:
            return None
        return area * NORMS[culture] / N_FRACTION

    # ---------- обработчики кнопок ----------
    def calc_total(self):
        t = self._calc_total_value()
        if t is None:
            QMessageBox.warning(self, 'Ошибка', 'Введите площадь и выберите культуру')
            return
        self.res_total.setText(f'Общая потребность: {t:.2f} ц')

    def calc_main(self):
        t = self._calc_total_value()
        if t is None:
            QMessageBox.warning(self, 'Ошибка', 'Введите площадь и выберите культуру')
            return
        self.res_main.setText(f'Основное внесение: {t * 0.5:.2f} ц')

    def calc_presowing(self):
        t = self._calc_total_value()
        if t is None:
            QMessageBox.warning(self, 'Ошибка', 'Введите площадь и выберите культуру')
            return
        self.res_presowing.setText(f'Припосевное: {t * 0.25:.2f} ц')

    def calc_topdressing(self):
        t = self._calc_total_value()
        if t is None:
            QMessageBox.warning(self, 'Ошибка', 'Введите площадь и выберите культуру')
            return
        self.res_topdressing.setText(f'Подкормка: {t * 0.25:.2f} ц')

    def save(self):
        if not self.year.text().isdigit():
            QMessageBox.warning(self, 'Ошибка', 'Укажите год (целое число)')
            return
        t = self._calc_total_value()
        if t is None:
            QMessageBox.warning(self, 'Ошибка', 'Введите площадь и выберите культуру')
            return
        culture = self.culture.currentText()
        session.add(Record(
            culture=culture,
            year=int(self.year.text()),
            area=float(self.area.text()),
            norm=NORMS[culture],
            total=t,
            main_=t * 0.5,
            presowing=t * 0.25,
            topdressing=t * 0.25,
        ))
        session.commit()
        QMessageBox.information(self, 'Готово', 'Запись сохранена')
        # сброс результатов и ввода
        for w in (self.res_total, self.res_main,
                  self.res_presowing, self.res_topdressing):
            w.setText(w.text().split(':')[0] + ': —')
        self.year.clear()
        self.area.clear()