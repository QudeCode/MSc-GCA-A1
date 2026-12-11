import enum

from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.common.database import Base


class Rol(enum.Enum):
    TRABAJADOR = "TRABAJADOR"
    RESPONSABLE = "RESPONSABLE"


class Usuario(Base):
    __tablename__ = "usuario"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario: Mapped[str] = mapped_column(String, unique=True)
    nombre: Mapped[str] = mapped_column(String)
    contrasena_hash: Mapped[str] = mapped_column(String)
    # native_enum=False: se guarda como VARCHAR con el nombre del valor.
    rol: Mapped[Rol] = mapped_column(Enum(Rol, native_enum=False))
