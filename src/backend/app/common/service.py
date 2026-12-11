from sqlalchemy.exc import SQLAlchemyError

from app.common import repository


def base_datos_responde() -> bool:
    try:
        repository.comprobar_conexion()
    except SQLAlchemyError:
        return False
    return True
