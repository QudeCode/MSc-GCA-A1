from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import entidades  # noqa: F401
from app.common import controller as common_controller
from app.common.database import crear_tablas
from app.recursos import controller as recursos_controller
from app.reservas import controller as reservas_controller
from app.usuarios import controller as usuarios_controller


@asynccontextmanager
async def lifespan(_: FastAPI):
    crear_tablas()
    yield


app = FastAPI(title="Reservas de recursos compartidos", lifespan=lifespan)

common_controller.registrar_manejadores_errores(app)
app.include_router(common_controller.router)
app.include_router(usuarios_controller.router)
app.include_router(recursos_controller.router)
app.include_router(reservas_controller.router)
