from pydantic import BaseModel


class LibroCrear(BaseModel):

    titulo: str
    autor: str
    anio: int
    disponible: bool = True


class Libro(LibroCrear):

    id: int