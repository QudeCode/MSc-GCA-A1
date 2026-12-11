import bcrypt

from app.usuarios import repository
from app.usuarios.model import Rol, Usuario


def hashear_contrasena(contrasena: str) -> str:
    return bcrypt.hashpw(contrasena.encode(), bcrypt.gensalt()).decode()


def crear_usuario(usuario: str, nombre: str, contrasena: str, rol: Rol) -> Usuario:
    return repository.guardar(
        Usuario(
            usuario=usuario,
            nombre=nombre,
            contrasena_hash=hashear_contrasena(contrasena),
            rol=rol,
        )
    )
