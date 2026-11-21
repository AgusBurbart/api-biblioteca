from fastapi import FastAPI
from schemas import Libro

app = FastAPI()

libros: list[dict] = []

@app.get("/")
def raiz():
    return {"mensaje": "API de la biblioteca"}

@app.get("/libros", response_model=list[Libro])
def listar_libros():
    return libros