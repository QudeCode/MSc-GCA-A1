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
