import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

RUTA_BD_POR_DEFECTO = Path(__file__).resolve().parents[2] / "reservas.db"
RUTA_BD = Path(os.getenv("RESERVAS_DB_PATH", RUTA_BD_POR_DEFECTO))

engine = create_engine(
    f"sqlite:///{RUTA_BD}",
    # FastAPI ejecuta los endpoints síncronos en varios hilos.
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


# Las entidades deben estar importadas antes de llamar a estas funciones,
# para que estén registradas en Base.metadata.


def crear_tablas() -> None:
    """Crea las tablas que no existan."""
    Base.metadata.create_all(engine)


def recrear_tablas() -> None:
    """Borra todas las tablas, con sus datos, y las vuelve a crear."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
