"""Importa todas las entidades para registrarlas en Base.metadata.

Lo importan main.py y seed.py antes de crear las tablas.
"""

from app.recursos.model import Equipo, Recurso, Sala, Vehiculo  # noqa: F401
from app.reservas.model import Reserva  # noqa: F401
from app.usuarios.model import Usuario  # noqa: F401
