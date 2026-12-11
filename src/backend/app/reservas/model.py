import enum
from datetime import date, datetime, time

from pydantic import BaseModel
from sqlalchemy import Date, DateTime, Enum, ForeignKey, String, Time
from sqlalchemy.orm import Mapped, mapped_column

from app.common.database import Base
from app.common.model import NoValido
from app.recursos.model import Modalidad

# --- Enumerados ------------------------------------------------------------


class EstadoReserva(enum.Enum):
    PENDIENTE = "PENDIENTE"
    APROBADA = "APROBADA"
    RECHAZADA = "RECHAZADA"
    CANCELADA = "CANCELADA"


# Las reservas en estos estados ocupan el recurso.
ESTADOS_VIVOS = (EstadoReserva.PENDIENTE, EstadoReserva.APROBADA)


# --- Entidades -------------------------------------------------------------
# hora_inicio y hora_fin solo las tienen las reservas de sala; las de
# vehículo y equipo son de día completo y las dejan a NULL.
# creada_en y resuelta_en se guardan en UTC.


class Reserva(Base):
    __tablename__ = "reserva"

    id: Mapped[int] = mapped_column(primary_key=True)
    recurso_id: Mapped[int] = mapped_column(ForeignKey("recurso.id"))
    solicitante_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    resuelta_por_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.id"))
    fecha: Mapped[date] = mapped_column(Date)
    hora_inicio: Mapped[time | None] = mapped_column(Time)
    hora_fin: Mapped[time | None] = mapped_column(Time)
    motivo: Mapped[str] = mapped_column(String)
    # native_enum=False: se guarda como VARCHAR con el nombre del valor.
    estado: Mapped[EstadoReserva] = mapped_column(Enum(EstadoReserva, native_enum=False))
    motivo_rechazo: Mapped[str | None] = mapped_column(String)
    resuelta_en: Mapped[datetime | None] = mapped_column(DateTime)
    creada_en: Mapped[datetime] = mapped_column(DateTime)


# --- DTO -------------------------------------------------------------------


class TramoDTO(BaseModel):
    """Un tramo de una hora en una sala; en vehículos y equipos, el día entero sin horas."""

    hora_inicio: time | None = None
    hora_fin: time | None = None
    libre: bool


class OcupacionDTO(BaseModel):
    fecha: date
    modalidad: Modalidad
    tramos: list[TramoDTO]


# --- Errores del dominio ---------------------------------------------------


class FechaFueraDePlazo(NoValido):
    def __init__(self) -> None:
        super().__init__(
            "FECHA_FUERA_DE_PLAZO", "La fecha debe estar entre hoy y dentro de 30 días."
        )
