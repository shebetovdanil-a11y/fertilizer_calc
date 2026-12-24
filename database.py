# database.py — модели БД и подключение к SQLite
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()

# Справочник норм внесения азота по культурам (из варианта)
NORMS = {
    'ячмень': 60,
    'пшеница': 100,
    'кукуруза': 10,
}
CULTURES = list(NORMS.keys())   # список для выпадающих списков
N_FRACTION = 0.34               # доля N в 1 ц удобрения


class Record(Base):
    __tablename__ = 'records'
    id          = Column(Integer, primary_key=True)
    culture     = Column(String)   # культура
    year        = Column(Integer)  # год
    area        = Column(Float)    # площадь, га
    norm        = Column(Float)    # норма внесения
    total       = Column(Float)    # общая потребность
    main_       = Column(Float)    # основное внесение (50%)
    presowing   = Column(Float)    # припосевное (25%)
    topdressing = Column(Float)    # подкормка (25%)


engine = create_engine('sqlite:///harvest.db')
Base.metadata.create_all(engine)
session = sessionmaker(bind=engine)()