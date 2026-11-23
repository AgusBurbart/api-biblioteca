from fastapi import FastAPI, HTTPException
from datos import cargar, guardar
from schemas import Libro, LibroActualizar, LibroCrear

app = FastAPI()

libros: list[dict] = cargar()
siguiente_id: int = max((libro["id"] for libro in libros), default=0) + 1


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


@app.post("/libros", response_model=Libro, status_code=201)
def crear_libro(datos: LibroCrear):
    global siguiente_id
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


@app.delete("/libros/{id}", status_code=204)
def borrar_libro(id: int):
    for libro in libros:
        if libro["id"] == id:
            libros.remove(libro)
            guardar(libros)
            return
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