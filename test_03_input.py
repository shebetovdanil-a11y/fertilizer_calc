import pytest
from PyQt5.QtWidgets import QMessageBox
from input_tab import InputTab
import database


def test_save_writes_record(monkeypatch):
    # Глушим всплывающее окно «Запись сохранена» — иначе тест зависнет
    monkeypatch.setattr(QMessageBox, 'information', lambda *a, **kw: None)

    tab = InputTab()
    tab.culture.setCurrentText('пшеница')
    tab.year.setText('2024')
    tab.area.setText('10')

    tab.save()

    records = database.session.query(database.Record).all()
    assert len(records) == 1
    assert records[0].culture == 'пшеница'
    assert records[0].year == 2024
    assert records[0].area == 10.0
    assert records[0].norm == 100
    assert records[0].total == pytest.approx(10 * 100 / 0.34)
    assert records[0].main_ == pytest.approx(10 * 100 / 0.34 * 0.5)