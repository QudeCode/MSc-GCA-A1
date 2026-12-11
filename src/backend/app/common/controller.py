from fastapi import APIRouter, Response, status

from app.common import service
from app.common.model import SaludDTO

router = APIRouter(prefix="/api")


@router.get("/salud", response_model=SaludDTO)
def salud(response: Response) -> SaludDTO:
    responde = service.base_datos_responde()
    if not responde:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return SaludDTO(base_datos=responde)
