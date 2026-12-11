from sqlalchemy import select

from app.common.database import SessionLocal
from app.usuarios.model import Usuario


def guardar(usuario: Usuario) -> Usuario:
    with SessionLocal(expire_on_commit=False) as session:
        session.add(usuario)
        session.commit()
        return usuario


def buscar_por_id(id_usuario: int) -> Usuario | None:
    with SessionLocal() as session:
        return session.get(Usuario, id_usuario)


def buscar_por_ids(ids_usuario: set[int]) -> list[Usuario]:
    if not ids_usuario:
        return []
    with SessionLocal() as session:
        return list(session.scalars(select(Usuario).where(Usuario.id.in_(ids_usuario))))


def buscar_por_usuario(usuario: str) -> Usuario | None:
    with SessionLocal() as session:
        return session.scalar(select(Usuario).where(Usuario.usuario == usuario))
