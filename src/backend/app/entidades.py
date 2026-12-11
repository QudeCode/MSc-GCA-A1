"""Importa todas las entidades para registrarlas en Base.metadata.

Lo importan main.py y seed.py antes de crear las tablas.
"""

from app.usuarios.model import Usuario  # noqa: F401
