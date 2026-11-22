from fastapi import FastAPI, HTTPException
from schemas import Libro, LibroActualizar, LibroCrear

app = FastAPI()

libros: list[dict] = []
siguiente_id: int = 1


@app.get("/")
def raiz():
    return {"mensaje": "API de la biblioteca"}


@app.get("/libros", response_model=list[Libro])
def listar_libros():
    return libros


@app.post("/libros", response_model=Libro, status_code=201)
def crear_libro(datos: LibroCrear):
    global siguiente_id
    libro = {"id": siguiente_id, **datos.model_dump()}
    siguiente_id += 1
    libros.append(libro)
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
            return
    raise HTTPException(status_code=404, detail="Libro no encontrado")


@app.put("/libros/{id}", response_model=Libro)
def reemplazar_libro(id: int, datos: LibroCrear):
    for libro in libros:
        if libro["id"] == id:
            libro.update(datos.model_dump())
            return libro
    raise HTTPException(status_code=404, detail="Libro no encontrado")


@app.patch("/libros/{id}", response_model=Libro)
def actualizar_libro(id: int, datos: LibroActualizar):
    for libro in libros:
        if libro["id"] == id:
            libro.update(datos.model_dump(exclude_unset=True))
            return libro
    raise HTTPException(status_code=404, detail="Libro no encontrado")