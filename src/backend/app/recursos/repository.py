from sqlalchemy import select

from app.common.database import SessionLocal
from app.recursos.model import Recurso, TipoRecurso


def guardar_todos(recursos: list[Recurso]) -> None:
    with SessionLocal(expire_on_commit=False) as session:
        session.add_all(recursos)
        session.commit()


def listar(activo: bool, tipo: TipoRecurso | None = None) -> list[Recurso]:
    consulta = select(Recurso).where(Recurso.activo == activo).order_by(Recurso.id)
    if tipo is not None:
        consulta = consulta.where(Recurso.tipo == tipo)
    with SessionLocal() as session:
        return list(session.scalars(consulta))


def buscar_por_id(id_recurso: int) -> Recurso | None:
    with SessionLocal() as session:
        return session.get(Recurso, id_recurso)


def buscar_por_ids(ids_recurso: set[int]) -> list[Recurso]:
    """Los recursos con esos ids, activos o no."""
    if not ids_recurso:
        return []
    with SessionLocal() as session:
        return list(session.scalars(select(Recurso).where(Recurso.id.in_(ids_recurso))))
