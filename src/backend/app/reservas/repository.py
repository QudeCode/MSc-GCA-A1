from datetime import date

from sqlalchemy import select

from app.common.database import SessionLocal
from app.reservas.model import ESTADOS_VIVOS, Reserva


def listar_vivas(id_recurso: int, fecha: date) -> list[Reserva]:
    """Las reservas pendientes o aprobadas de un recurso en una fecha."""
    consulta = (
        select(Reserva)
        .where(
            Reserva.recurso_id == id_recurso,
            Reserva.fecha == fecha,
            Reserva.estado.in_(ESTADOS_VIVOS),
        )
        .order_by(Reserva.hora_inicio, Reserva.id)
    )
    with SessionLocal() as session:
        return list(session.scalars(consulta))
