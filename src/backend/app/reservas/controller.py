from datetime import date

from fastapi import APIRouter, Depends

from app.reservas import service
from app.reservas.model import OcupacionDTO
from app.usuarios.controller import usuario_actual

# Todos los endpoints de reservas exigen sesión.
router = APIRouter(prefix="/api", dependencies=[Depends(usuario_actual)])


# La ruta cuelga de /recursos, pero la ocupación es del módulo reservas.
@router.get("/recursos/{id_recurso}/ocupacion", response_model=OcupacionDTO)
def ocupacion(id_recurso: int, fecha: date) -> OcupacionDTO:
    return service.consultar_ocupacion(id_recurso, fecha)
