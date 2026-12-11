from pydantic import BaseModel


class SaludDTO(BaseModel):
    base_datos: bool
