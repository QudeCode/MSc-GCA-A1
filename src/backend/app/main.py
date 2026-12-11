from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import entidades  # noqa: F401
from app.common import controller as common_controller
from app.common.database import crear_tablas


@asynccontextmanager
async def lifespan(_: FastAPI):
    crear_tablas()
    yield


app = FastAPI(title="Reservas de recursos compartidos", lifespan=lifespan)

app.include_router(common_controller.router)
