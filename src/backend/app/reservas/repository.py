from datetime import date

from sqlalchemy import select

from app.common.database import SessionLocal
from app.reservas.model import ESTADOS_VIVOS, Reserva


def guardar(reserva: Reserva) -> Reserva:
    with SessionLocal(expire_on_commit=False) as session:
        session.add(reserva)
        session.commit()
        return reserva


def listar_de_solicitante(id_usuario: int) -> list[Reserva]:
    """Las reservas de un usuario, de la fecha más reciente a la más antigua."""
    consulta = (
        select(Reserva)
        .where(Reserva.solicitante_id == id_usuario)
        .order_by(Reserva.fecha.desc(), Reserva.hora_inicio.desc(), Reserva.id.desc())
    )
    with SessionLocal() as session:
        return list(session.scalars(consulta))


def listar_vivas_entre(id_recurso: int, desde: date, hasta: date) -> list[Reserva]:
    """Las reservas pendientes o aprobadas de un recurso entre dos fechas, las dos incluidas."""
    consulta = (
        select(Reserva)
        .where(
            Reserva.recurso_id == id_recurso,
            Reserva.fecha >= desde,
            Reserva.fecha <= hasta,
            Reserva.estado.in_(ESTADOS_VIVOS),
        )
        .order_by(Reserva.fecha, Reserva.hora_inicio, Reserva.id)
    )
    with SessionLocal() as session:
        return list(session.scalars(consulta))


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
