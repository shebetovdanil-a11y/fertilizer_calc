import os
import sys
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

if os.name == 'nt':
    _qt_plugins = Path(sys.prefix) / 'Lib' / 'site-packages' / 'PyQt5' / 'Qt5' / 'plugins'
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(_qt_plugins / 'platforms')
    os.environ['QT_PLUGIN_PATH'] = str(_qt_plugins)

import pytest
from PyQt5.QtWidgets import QApplication


@pytest.fixture(scope='session', autouse=True)
def qapp():
    """Один QApplication на все тесты."""
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def clean_db(monkeypatch):
    """Свежая БД в памяти для каждого теста."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    import database, input_tab, chart_tab

    engine = create_engine('sqlite:///:memory:')
    database.Base.metadata.create_all(engine)
    sess = sessionmaker(bind=engine)()

    # подменяем общую сессию во ВСЕХ модулях, где она импортирована
    for mod in (database, input_tab, chart_tab):
        monkeypatch.setattr(mod, 'session', sess)

    yield sess
    sess.close()