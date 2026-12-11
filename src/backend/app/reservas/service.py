from datetime import date, time

from app.recursos import service as recursos_service
from app.recursos.model import Modalidad
from app.reservas.model import OcupacionDTO, TramoDTO

# Las salas se reservan en tramos de una hora entre estas horas.
HORA_APERTURA = 8
HORA_CIERRE = 20


def consultar_ocupacion(id_recurso: int, fecha: date) -> OcupacionDTO:
    """La ocupación de un recurso activo en una fecha.

    Por ahora todos los tramos salen libres: faltan las reglas.
    """
    recurso = recursos_service.obtener_activo(id_recurso)
    return OcupacionDTO(
        fecha=fecha,
        modalidad=recurso.modalidad,
        tramos=_tramos(recurso.modalidad),
    )


def _tramos(modalidad: Modalidad) -> list[TramoDTO]:
    if modalidad is Modalidad.POR_HORAS:
        return [
            TramoDTO(hora_inicio=time(hora), hora_fin=time(hora + 1), libre=True)
            for hora in range(HORA_APERTURA, HORA_CIERRE)
        ]
    return [TramoDTO(libre=True)]
