import pytest
from input_tab import InputTab


def test_total_formula():
    tab = InputTab()
    tab.culture.setCurrentText('ячмень')
    tab.area.setText('10')

    assert tab._calc_total_value() == pytest.approx(10 * 60 / 0.34)