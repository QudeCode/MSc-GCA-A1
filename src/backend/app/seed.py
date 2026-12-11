"""Datos iniciales. Borra todo lo que haya y lo vuelve a cargar.

Se lanza desde src/backend con: python -m app.seed
"""

from app import entidades  # noqa: F401
from app.common.database import RUTA_BD, recrear_tablas
from app.usuarios import service as usuarios_service
from app.usuarios.model import Rol

CONTRASENA = "Reservas2026"

USUARIOS = [
    ("raul.quiros", "Raúl Quirós", Rol.RESPONSABLE),
    ("joan.iniesta", "Joan Iniesta", Rol.RESPONSABLE),
    ("jordi.vinyolas", "Jordi Vinyolas", Rol.TRABAJADOR),
    ("carlos.abos", "Carlos Abós", Rol.TRABAJADOR),
    ("sonia.moreno", "Sonia Moreno", Rol.TRABAJADOR),
]


def main() -> None:
    recrear_tablas()
    for usuario, nombre, rol in USUARIOS:
        usuarios_service.crear_usuario(usuario, nombre, CONTRASENA, rol)
    print(f"Datos iniciales cargados en {RUTA_BD}: {len(USUARIOS)} usuarios.")


if __name__ == "__main__":
    main()
