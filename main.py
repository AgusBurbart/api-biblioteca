from fastapi import FastAPI, HTTPException

from datos import cargar, guardar
from schemas import Libro, LibroActualizar, LibroCrear

app = FastAPI()

# Estado en memoria, cargado desde el archivo al iniciar
libros: list[dict] = cargar()
siguiente_id: int = max((libro["id"] for libro in libros), default=0) + 1


def existe_duplicado(titulo: str, autor: str) -> bool:
    """Indica si ya hay un libro con ese titulo y autor (sin distinguir mayusculas)."""
    for libro in libros:
        if (
            libro["titulo"].lower() == titulo.lower()
            and libro["autor"].lower() == autor.lower()
        ):
            return True
    return False


@app.get("/")
def raiz():
    return {"mensaje": "API de la biblioteca"}


@app.get("/libros", response_model=list[Libro])
def listar_libros(
    autor: str | None = None,
    disponible: bool | None = None,
    desde: int = 0,
    limite: int = 100,
):
    resultado = libros

    if autor is not None:
        resultado = [
            libro for libro in resultado
            if libro["autor"].lower() == autor.lower()
        ]

    if disponible is not None:
        resultado = [
            libro for libro in resultado
            if libro["disponible"] == disponible
        ]

    return resultado[desde:desde + limite]


@app.get("/libros/buscar", response_model=list[Libro]) 
def buscar_libros(texto: str):
    texto_min = texto.lower()
    return [
        libro for libro in libros
        if texto_min in libro["titulo"].lower()
        or texto_min in libro["autor"].lower()
    ]


@app.post("/libros", response_model=Libro, status_code=201)
def crear_libro(datos: LibroCrear):
    global siguiente_id

    if existe_duplicado(datos.titulo, datos.autor):
        raise HTTPException(
            status_code=409,
            detail="Ya existe un libro con ese titulo y autor",
        )

    libro = {"id": siguiente_id, **datos.model_dump()}
    siguiente_id += 1
    libros.append(libro)
    guardar(libros)
    return libro


@app.get("/libros/{id}", response_model=Libro)           
def obtener_libro(id: int):
    for libro in libros:
        if libro["id"] == id:
            return libro
    raise HTTPException(status_code=404, detail="Libro no encontrado")


@app.put("/libros/{id}", response_model=Libro)
def reemplazar_libro(id: int, datos: LibroCrear):
    for libro in libros:
        if libro["id"] == id:
            libro.update(datos.model_dump())
            guardar(libros)
            return libro
    raise HTTPException(status_code=404, detail="Libro no encontrado")


@app.patch("/libros/{id}", response_model=Libro)
def actualizar_libro(id: int, datos: LibroActualizar):
    for libro in libros:
        if libro["id"] == id:
            libro.update(datos.model_dump(exclude_unset=True))
            guardar(libros)
            return libro
    raise HTTPException(status_code=404, detail="Libro no encontrado")


@app.delete("/libros/{id}", status_code=204)
def borrar_libro(id: int):
    for libro in libros:
        if libro["id"] == id:
            libros.remove(libro)
            guardar(libros)
            return
    raise HTTPException(status_code=404, detail="Libro no encontrado")