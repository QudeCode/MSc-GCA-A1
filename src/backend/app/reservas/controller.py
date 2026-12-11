from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query, status

from app.common import service as common_service
from app.reservas import service
from app.reservas.model import CrearReservaDTO, OcupacionDTO, OcupacionMesDTO, ReservaDTO
from app.usuarios.controller import usuario_actual
from app.usuarios.model import Usuario

# Todos los endpoints de reservas exigen sesión.
router = APIRouter(prefix="/api", dependencies=[Depends(usuario_actual)])

UsuarioActual = Annotated[Usuario, Depends(usuario_actual)]

# Ejemplos válidos para /docs, con los recursos de los datos iniciales.
# La fecha es la de mañana al arrancar el servidor, para que esté en plazo.
_MANANA = (common_service.hoy() + timedelta(days=1)).isoformat()
_EJEMPLOS_CREAR = {
    "sala": {
        "summary": "Sala, por horas",
        "value": {
            "recurso_id": 1,
            "fecha": _MANANA,
            "hora_inicio": "10:00",
            "hora_fin": "12:00",
            "motivo": "Reunión de equipo",
        },
    },
    "dia_completo": {
        "summary": "Vehículo o equipo, día completo",
        "value": {"recurso_id": 11, "fecha": _MANANA, "motivo": "Visita a un cliente"},
    },
}


# La ruta cuelga de /recursos, pero la ocupación es del módulo reservas.
@router.get("/recursos/{id_recurso}/ocupacion", response_model=OcupacionDTO)
def ocupacion(id_recurso: int, fecha: date) -> OcupacionDTO:
    return service.consultar_ocupacion(id_recurso, fecha)


@router.get("/recursos/{id_recurso}/ocupacion/mes", response_model=OcupacionMesDTO)
def ocupacion_mes(
    id_recurso: int,
    mes: Annotated[str, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$", examples=["2026-12"])],
) -> OcupacionMesDTO:
    anio, numero_mes = (int(parte) for parte in mes.split("-"))
    return service.consultar_ocupacion_mes(id_recurso, anio, numero_mes)


@router.post("/reservas", response_model=ReservaDTO, status_code=status.HTTP_201_CREATED)
def crear(
    datos: Annotated[CrearReservaDTO, Body(openapi_examples=_EJEMPLOS_CREAR)],
    usuario: UsuarioActual,
) -> ReservaDTO:
    return service.crear_reserva(datos, usuario)


@router.get("/reservas/mias", response_model=list[ReservaDTO])
def mias(usuario: UsuarioActual) -> list[ReservaDTO]:
    return service.listar_mias(usuario)
