from fastapi import FastAPI

from app.common import controller as common_controller

app = FastAPI(title="Reservas de recursos compartidos")

app.include_router(common_controller.router)
