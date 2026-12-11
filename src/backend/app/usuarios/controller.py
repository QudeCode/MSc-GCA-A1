from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.usuarios import service
from app.usuarios.model import LoginDTO, Rol, SesionDTO, Usuario, UsuarioDTO

router = APIRouter(prefix="/api")

# auto_error=False: si falta la cabecera, el service lanza SesionRequerida
# con la forma común de los errores, en vez del error propio de FastAPI.
_bearer = HTTPBearer(auto_error=False)


# --- Dependencias para exigir sesión y rol ---------------------------------
# Uso en cualquier endpoint:
#   usuario: Usuario = Depends(usuario_actual)
#   usuario: Usuario = Depends(exigir_responsable)


def usuario_actual(
    credenciales: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> Usuario:
    return service.usuario_del_token(credenciales.credentials if credenciales else None)


def exigir_responsable(usuario: Annotated[Usuario, Depends(usuario_actual)]) -> Usuario:
    return service.exigir_rol(usuario, Rol.RESPONSABLE)


# --- Endpoints -------------------------------------------------------------


@router.post("/auth/login", response_model=SesionDTO)
def login(datos: LoginDTO) -> SesionDTO:
    token, usuario = service.iniciar_sesion(datos.usuario, datos.contrasena)
    return SesionDTO(token=token, usuario=UsuarioDTO.model_validate(usuario))


@router.get("/usuarios/yo", response_model=UsuarioDTO)
def yo(usuario: Annotated[Usuario, Depends(usuario_actual)]) -> UsuarioDTO:
    return UsuarioDTO.model_validate(usuario)
