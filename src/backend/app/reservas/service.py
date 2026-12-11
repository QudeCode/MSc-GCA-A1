from datetime import date, datetime, time, timedelta

from app.common import service as common_service
from app.recursos import service as recursos_service
from app.recursos.model import Modalidad
from app.reservas import repository
from app.reservas.model import FechaFueraDePlazo, OcupacionDTO, Reserva, TramoDTO

# Las salas se reservan en tramos de una hora entre estas horas.
HORA_APERTURA = 8
HORA_CIERRE = 20

# Una reserva de día completo empieza a esta hora.
INICIO_DIA_COMPLETO = time(8)

# Se puede reservar, y consultar la ocupación, de hoy a hoy + este número de días.
DIAS_DE_ANTELACION = 30


# --- Ocupación -------------------------------------------------------------


def consultar_ocupacion(id_recurso: int, fecha: date) -> OcupacionDTO:
    """La ocupación de un recurso activo en una fecha del plazo admitido.

    Un tramo está ocupado si lo pisa una reserva viva, del todo o en parte, o
    si ya ha empezado. Así, libre significa siempre que se puede reservar.
    """
    ahora = common_service.ahora()
    _comprobar_plazo(fecha, ahora.date())
    recurso = recursos_service.obtener_activo(id_recurso)
    reservas = repository.listar_vivas(id_recurso, fecha)

    if recurso.modalidad is Modalidad.POR_HORAS:
        tramos = [
            _tramo_de_sala(fecha, time(hora), time(hora + 1), reservas, ahora)
            for hora in range(HORA_APERTURA, HORA_CIERRE)
        ]
    else:
        tramos = [_tramo_de_dia_completo(fecha, reservas, ahora)]

    return OcupacionDTO(fecha=fecha, modalidad=recurso.modalidad, tramos=tramos)


def _tramo_de_sala(
    fecha: date, inicio: time, fin: time, reservas: list[Reserva], ahora: datetime
) -> TramoDTO:
    ocupado = _ha_empezado(fecha, inicio, ahora) or any(
        _pisa_tramo(reserva, inicio, fin) for reserva in reservas
    )
    return TramoDTO(hora_inicio=inicio, hora_fin=fin, libre=not ocupado)


def _tramo_de_dia_completo(fecha: date, reservas: list[Reserva], ahora: datetime) -> TramoDTO:
    # Cualquier reserva viva del día ocupa el día entero.
    ocupado = _ha_empezado(fecha, INICIO_DIA_COMPLETO, ahora) or bool(reservas)
    return TramoDTO(libre=not ocupado)


def _pisa_tramo(reserva: Reserva, inicio: time, fin: time) -> bool:
    """Si la reserva coincide con el tramo [inicio, fin), del todo o en parte."""
    if reserva.hora_inicio is None or reserva.hora_fin is None:
        # Una reserva sin horas ocupa el día entero.
        return True
    return reserva.hora_inicio < fin and reserva.hora_fin > inicio


# --- Reglas de fechas comunes ----------------------------------------------


def _comprobar_plazo(fecha: date, hoy: date) -> None:
    """Lanza FechaFueraDePlazo si la fecha no está entre hoy y hoy + 30 días."""
    if not hoy <= fecha <= hoy + timedelta(days=DIAS_DE_ANTELACION):
        raise FechaFueraDePlazo()


def _ha_empezado(fecha: date, inicio: time, ahora: datetime) -> bool:
    """Si algo que empieza en esa fecha y hora (de Madrid) ya ha empezado."""
    return datetime.combine(fecha, inicio, tzinfo=ahora.tzinfo) <= ahora
