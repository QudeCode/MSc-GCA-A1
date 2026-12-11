from sqlalchemy import text

from app.common.database import SessionLocal


def comprobar_conexion() -> None:
    """Lanza una excepción de SQLAlchemy si la base de datos no responde."""
    with SessionLocal() as session:
        session.execute(text("SELECT 1"))
