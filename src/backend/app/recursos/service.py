from app.recursos import repository
from app.recursos.model import Recurso, RecursoNoEncontrado, TipoRecurso


def crear_recursos(recursos: list[Recurso]) -> None:
    repository.guardar_todos(recursos)


def listar_activos(tipo: TipoRecurso | None = None) -> list[Recurso]:
    """Los recursos activos, de un tipo o de todos."""
    return repository.listar(activo=True, tipo=tipo)


def obtener_por_ids(ids_recurso: set[int]) -> dict[int, Recurso]:
    """Los recursos con esos ids, por id, incluidos los inactivos.

    Las reservas de un recurso inactivo siguen apareciendo a su solicitante.
    """
    return {recurso.id: recurso for recurso in repository.buscar_por_ids(ids_recurso)}


def obtener_activo(id_recurso: int) -> Recurso:
    """El recurso, si existe y está activo; si no, RecursoNoEncontrado."""
    recurso = repository.buscar_por_id(id_recurso)
    if recurso is None or not recurso.activo:
        raise RecursoNoEncontrado()
    return recurso
