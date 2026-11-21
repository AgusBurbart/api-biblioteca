from fastapi import FastAPI
from schemas import Libro,LibroCrear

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