from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

from sqlalchemy.exc import SQLAlchemyError

from app.common import repository

ZONA_HORARIA = ZoneInfo("Europe/Madrid")


def base_datos_responde() -> bool:
    try:
        repository.comprobar_conexion()
    except SQLAlchemyError:
        return False
    return True


# --- Reloj -----------------------------------------------------------------
# Único sitio donde se consulta el reloj del servidor. Las reglas usan
# ahora() y hoy(); en los tests basta con sustituir ahora().


def ahora() -> datetime:
    """La fecha y hora actuales en Madrid, con zona horaria."""
    return datetime.now(ZONA_HORARIA)


def hoy() -> date:
    """La fecha actual en Madrid."""
    return ahora().date()


def a_utc(momento: datetime) -> datetime:
    """El mismo instante en UTC y sin zona horaria, como se guarda en la base de datos."""
    return momento.astimezone(timezone.utc).replace(tzinfo=None)
