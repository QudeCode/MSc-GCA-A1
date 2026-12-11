import enum

from pydantic import BaseModel, ConfigDict
from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.common.database import Base
from app.common.model import NoAutenticado, SinPermiso

# --- Enumerados ------------------------------------------------------------


class Rol(enum.Enum):
    TRABAJADOR = "TRABAJADOR"
    RESPONSABLE = "RESPONSABLE"


# --- Entidades -------------------------------------------------------------


class Usuario(Base):
    __tablename__ = "usuario"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario: Mapped[str] = mapped_column(String, unique=True)
    nombre: Mapped[str] = mapped_column(String)
    contrasena_hash: Mapped[str] = mapped_column(String)
    # native_enum=False: se guarda como VARCHAR con el nombre del valor.
    rol: Mapped[Rol] = mapped_column(Enum(Rol, native_enum=False))


# --- DTO -------------------------------------------------------------------


class LoginDTO(BaseModel):
    usuario: str
    contrasena: str


class UsuarioDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario: str
    nombre: str
    rol: Rol


class SesionDTO(BaseModel):
    token: str
    usuario: UsuarioDTO


# --- Errores del dominio ---------------------------------------------------


class CredencialesInvalidas(NoAutenticado):
    def __init__(self) -> None:
        super().__init__("CREDENCIALES_INVALIDAS", "Usuario o contraseña incorrectos.")


class SesionRequerida(NoAutenticado):
    def __init__(self) -> None:
        super().__init__("SESION_REQUERIDA", "Debes iniciar sesión.")


class SesionCaducada(NoAutenticado):
    def __init__(self) -> None:
        super().__init__("SESION_CADUCADA", "Tu sesión ha caducado. Vuelve a iniciar sesión.")


class SesionInvalida(NoAutenticado):
    def __init__(self) -> None:
        super().__init__("SESION_INVALIDA", "La sesión no es válida. Vuelve a iniciar sesión.")


class PermisoDenegado(SinPermiso):
    def __init__(self) -> None:
        super().__init__("PERMISO_DENEGADO", "No tienes permiso para realizar esta operación.")
