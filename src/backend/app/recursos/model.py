import enum
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.common.database import Base
from app.common.model import NoEncontrado

# --- Enumerados ------------------------------------------------------------


class TipoRecurso(enum.Enum):
    SALA = "SALA"
    VEHICULO = "VEHICULO"
    EQUIPO = "EQUIPO"


class Modalidad(enum.Enum):
    POR_HORAS = "POR_HORAS"
    DIA_COMPLETO = "DIA_COMPLETO"


# --- Entidades -------------------------------------------------------------
# Una sola tabla, "recurso", con "tipo" como discriminador. Las columnas
# propias de cada tipo admiten NULL en la tabla, porque los otros tipos no
# las usan; que sean obligatorias para su tipo lo asegura quien crea el recurso.


class Recurso(Base):
    __tablename__ = "recurso"

    id: Mapped[int] = mapped_column(primary_key=True)
    tipo: Mapped[TipoRecurso] = mapped_column(Enum(TipoRecurso, native_enum=False))
    nombre: Mapped[str] = mapped_column(String)
    descripcion: Mapped[str] = mapped_column(String)
    ubicacion: Mapped[str] = mapped_column(String)
    activo: Mapped[bool] = mapped_column(default=True)

    # with_polymorphic="*": al consultar Recurso se leen también las columnas
    # de las subclases. Si no, quedan pendientes de cargar y fallan al usarlas
    # con la sesión ya cerrada.
    __mapper_args__ = {"polymorphic_on": "tipo", "with_polymorphic": "*"}

    @property
    def modalidad(self) -> Modalidad:
        raise NotImplementedError


class Sala(Recurso):
    capacidad: Mapped[int] = mapped_column(nullable=True)

    __mapper_args__ = {"polymorphic_identity": TipoRecurso.SALA}

    @property
    def modalidad(self) -> Modalidad:
        return Modalidad.POR_HORAS


class Vehiculo(Recurso):
    matricula: Mapped[str] = mapped_column(String, nullable=True)

    __mapper_args__ = {"polymorphic_identity": TipoRecurso.VEHICULO}

    @property
    def modalidad(self) -> Modalidad:
        return Modalidad.DIA_COMPLETO


class Equipo(Recurso):
    numero_serie: Mapped[str] = mapped_column(String, nullable=True)

    __mapper_args__ = {"polymorphic_identity": TipoRecurso.EQUIPO}

    @property
    def modalidad(self) -> Modalidad:
        return Modalidad.DIA_COMPLETO


# --- DTO -------------------------------------------------------------------
# Un DTO por tipo, con los datos comunes y solo el dato propio de su tipo.


class _RecursoBaseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    descripcion: str
    ubicacion: str
    modalidad: Modalidad


class SalaDTO(_RecursoBaseDTO):
    tipo: Literal[TipoRecurso.SALA]
    capacidad: int


class VehiculoDTO(_RecursoBaseDTO):
    tipo: Literal[TipoRecurso.VEHICULO]
    matricula: str


class EquipoDTO(_RecursoBaseDTO):
    tipo: Literal[TipoRecurso.EQUIPO]
    numero_serie: str


RecursoDTO = Annotated[Union[SalaDTO, VehiculoDTO, EquipoDTO], Field(discriminator="tipo")]


# --- Errores del dominio ---------------------------------------------------


class RecursoNoEncontrado(NoEncontrado):
    def __init__(self) -> None:
        super().__init__("RECURSO_NO_ENCONTRADO", "El recurso no existe.")
