from pydantic import BaseModel, ConfigDict, Field


class LibroCrear(BaseModel):
    titulo: str = Field(min_length=3, max_length=100)
    autor: str = Field(min_length=3, max_length=60)
    anio: int = Field(ge=1000, le=2100)
    disponible: bool = True


class LibroActualizar(BaseModel):
    titulo: str | None = Field(default=None, min_length=3, max_length=100)
    autor: str | None = Field(default=None, min_length=3, max_length=60)
    anio: int | None = Field(default=None, ge=1000, le=2100)
    disponible: bool | None = None


class Libro(LibroCrear):
    # Permite crear este schema directamente desde un objeto de SQLAlchemy
    # (LibroDB), no solo desde un diccionario.
    model_config = ConfigDict(from_attributes=True)

    id: int
