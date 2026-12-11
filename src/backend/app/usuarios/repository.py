from app.common.database import SessionLocal
from app.usuarios.model import Usuario


def guardar(usuario: Usuario) -> Usuario:
    with SessionLocal(expire_on_commit=False) as session:
        session.add(usuario)
        session.commit()
        return usuario
