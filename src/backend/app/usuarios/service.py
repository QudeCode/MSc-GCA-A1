import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.usuarios import repository
from app.usuarios.model import (
    CredencialesInvalidas,
    PermisoDenegado,
    Rol,
    SesionCaducada,
    SesionInvalida,
    SesionRequerida,
    Usuario,
)

JWT_SECRET = os.getenv(
    "RESERVAS_JWT_SECRET", "clave-solo-para-desarrollo-local-no-usar-fuera-de-local"
)
JWT_ALGORITMO = "HS256"
DURACION_SESION = timedelta(hours=8)

# bcrypt no admite contraseñas de más de 72 bytes.
_MAX_BYTES_CONTRASENA = 72


# --- Contraseñas -----------------------------------------------------------


def hashear_contrasena(contrasena: str) -> str:
    return bcrypt.hashpw(contrasena.encode(), bcrypt.gensalt()).decode()


def _contrasena_correcta(contrasena: str, contrasena_hash: str) -> bool:
    datos = contrasena.encode()
    if len(datos) > _MAX_BYTES_CONTRASENA:
        return False
    return bcrypt.checkpw(datos, contrasena_hash.encode())


# --- Usuarios --------------------------------------------------------------


def crear_usuario(usuario: str, nombre: str, contrasena: str, rol: Rol) -> Usuario:
    return repository.guardar(
        Usuario(
            usuario=usuario,
            nombre=nombre,
            contrasena_hash=hashear_contrasena(contrasena),
            rol=rol,
        )
    )


def obtener_por_ids(ids_usuario: set[int]) -> dict[int, Usuario]:
    """Los usuarios con esos ids, por id."""
    return {usuario.id: usuario for usuario in repository.buscar_por_ids(ids_usuario)}


# --- Sesión ----------------------------------------------------------------


def iniciar_sesion(usuario: str, contrasena: str) -> tuple[str, Usuario]:
    """Devuelve el token y el usuario, o lanza CredencialesInvalidas."""
    encontrado = repository.buscar_por_usuario(usuario)
    if encontrado is None or not _contrasena_correcta(contrasena, encontrado.contrasena_hash):
        raise CredencialesInvalidas()
    return _crear_token(encontrado), encontrado


def _crear_token(usuario: Usuario) -> str:
    ahora = datetime.now(timezone.utc)
    datos = {"sub": str(usuario.id), "iat": ahora, "exp": ahora + DURACION_SESION}
    return jwt.encode(datos, JWT_SECRET, algorithm=JWT_ALGORITMO)


def usuario_del_token(token: str | None) -> Usuario:
    """Devuelve el usuario de la sesión o lanza el error de sesión que toque."""
    if not token:
        raise SesionRequerida()
    try:
        datos = jwt.decode(
            token, JWT_SECRET, algorithms=[JWT_ALGORITMO], options={"require": ["sub", "exp"]}
        )
        id_usuario = int(datos["sub"])
    except jwt.ExpiredSignatureError:
        raise SesionCaducada() from None
    except (jwt.InvalidTokenError, ValueError):
        raise SesionInvalida() from None

    usuario = repository.buscar_por_id(id_usuario)
    if usuario is None:
        raise SesionInvalida()
    return usuario


def exigir_rol(usuario: Usuario, rol: Rol) -> Usuario:
    if usuario.rol != rol:
        raise PermisoDenegado()
    return usuario
