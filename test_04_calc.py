from input_tab import InputTab


def test_calc_shows_result_in_label():
    tab = InputTab()
    tab.culture.setCurrentText('ячмень')
    tab.area.setText('10')

    tab.calc_total()

    assert '1764.71' in tab.res_total.text()


def test_calc_main_shows_half_in_label():
    tab = InputTab()
    tab.culture.setCurrentText('ячмень')
    tab.area.setText('10')

    tab.calc_main()

    assert '882.35' in tab.res_main.text()