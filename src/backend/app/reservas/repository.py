from datetime import date
from typing import Any

from sqlalchemy import select, update

from app.common.database import SessionLocal
from app.reservas.model import ESTADOS_VIVOS, EstadoReserva, Reserva


def buscar_por_id(id_reserva: int) -> Reserva | None:
    with SessionLocal() as session:
        return session.get(Reserva, id_reserva)


def listar_pendientes_desde(fecha: date) -> list[Reserva]:
    """Las reservas pendientes de esa fecha en adelante, por fecha y hora de inicio."""
    consulta = (
        select(Reserva)
        .where(Reserva.estado == EstadoReserva.PENDIENTE, Reserva.fecha >= fecha)
        .order_by(Reserva.fecha, Reserva.hora_inicio, Reserva.id)
    )
    with SessionLocal() as session:
        return list(session.scalars(consulta))


def cambiar_estado(
    id_reserva: int,
    estados_admitidos: tuple[EstadoReserva, ...],
    nuevo_estado: EstadoReserva,
    **campos: Any,
) -> bool:
    """Cambia el estado solo si la reserva sigue en uno de los estados admitidos.

    Lo comprueba y lo cambia en una sola sentencia, así que si dos operaciones
    llegan a la vez, solo la primera lo consigue. Devuelve si lo ha cambiado.
    """
    sentencia = (
        update(Reserva)
        .where(Reserva.id == id_reserva, Reserva.estado.in_(estados_admitidos))
        .values(estado=nuevo_estado, **campos)
    )
    with SessionLocal() as session:
        resultado = session.execute(sentencia)
        session.commit()
        return resultado.rowcount == 1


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
