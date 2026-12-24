import gc
import os
import sys
from pathlib import Path

if os.name != 'nt':
    os.environ['QT_QPA_PLATFORM'] = 'minimal'
    os.environ['QT_XCB_GL_INTEGRATION'] = 'none'
    os.environ['LIBGL_ALWAYS_SOFTWARE'] = '1'
    os.environ.pop('QT_QPA_PLATFORM_PLUGIN_PATH', None)
    os.environ.pop('QT_PLUGIN_PATH', None)
else:
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    _qt_plugins = Path(sys.prefix) / 'Lib' / 'site-packages' / 'PyQt5' / 'Qt5' / 'plugins'
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(_qt_plugins / 'platforms')
    os.environ['QT_PLUGIN_PATH'] = str(_qt_plugins)

import pytest
from PyQt5.QtWidgets import QApplication


@pytest.fixture(scope='session', autouse=True)
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app
    for w in list(app.topLevelWidgets()):
        w.close()
        w.deleteLater()
    app.processEvents()
    gc.collect()


@pytest.fixture(autouse=True)
def cleanup_widgets(qapp):
    yield
    for w in list(qapp.topLevelWidgets()):
        w.close()
        w.deleteLater()
    qapp.processEvents()
    gc.collect()


@pytest.fixture(autouse=True)
def clean_db(monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    import database, input_tab, chart_tab

    engine = create_engine('sqlite:///:memory:')
    database.Base.metadata.create_all(engine)
    sess = sessionmaker(bind=engine)()

    for mod in (database, input_tab, chart_tab):
        monkeypatch.setattr(mod, 'session', sess)

    yield sess
    sess.close()