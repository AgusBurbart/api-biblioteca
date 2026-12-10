from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import LibroDB
from schemas import Libro, LibroActualizar, LibroCrear


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Crea las tablas al iniciar, si todavía no existen.
    Base.metadata.create_all(bind=engine)
    yield


# Atajo para pedir una sesion de base en cada endpoint.
Db = Annotated[Session, Depends(get_db)]

app = FastAPI(
    title="API de la Biblioteca",
    description="API REST para gestionar el catálogo de una biblioteca.",
    version="2.0.0",
    lifespan=lifespan,
)


def buscar_o_404(db: Session, id: int) -> LibroDB:
    """Devuelve el libro con ese id o corta con un 404."""
    libro = db.get(LibroDB, id)
    if libro is None:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return libro


def existe_duplicado(db: Session, titulo: str, autor: str, excluir_id: int | None = None) -> bool:
    """Indica si ya hay un libro con ese titulo y autor (sin distinguir mayusculas).

    `excluir_id` sirve al editar: el propio libro no cuenta como duplicado.
    """
    consulta = select(LibroDB).where(
        func.lower(LibroDB.titulo) == titulo.lower(),
        func.lower(LibroDB.autor) == autor.lower(),
    )
    if excluir_id is not None:
        consulta = consulta.where(LibroDB.id != excluir_id)
    return db.scalars(consulta).first() is not None


def error_duplicado() -> HTTPException:
    return HTTPException(status_code=409, detail="Ya existe un libro con ese titulo y autor")


@app.get("/")
def raiz():
    return {"mensaje": "API de la biblioteca", "documentacion": "/docs"}


@app.get("/libros", response_model=list[Libro])
def listar_libros(
    db: Db,
    autor: str | None = None,
    disponible: bool | None = None,
    desde: Annotated[int, Query(ge=0)] = 0,
    limite: Annotated[int, Query(ge=1, le=100)] = 100,
):
    consulta = select(LibroDB).order_by(LibroDB.id)

    if autor is not None:
        consulta = consulta.where(func.lower(LibroDB.autor) == autor.lower())

    if disponible is not None:
        consulta = consulta.where(LibroDB.disponible == disponible)

    return db.scalars(consulta.offset(desde).limit(limite)).all()


@app.get("/libros/buscar", response_model=list[Libro])
def buscar_libros(db: Db, texto: Annotated[str, Query(min_length=1)]):
    patron = f"%{texto.lower()}%"
    consulta = select(LibroDB).where(
        or_(
            func.lower(LibroDB.titulo).like(patron),
            func.lower(LibroDB.autor).like(patron),
        )
    )
    return db.scalars(consulta.order_by(LibroDB.id)).all()


@app.post("/libros", response_model=Libro, status_code=201)
def crear_libro(datos: LibroCrear, db: Db):
    if existe_duplicado(db, datos.titulo, datos.autor):
        raise error_duplicado()

    libro = LibroDB(**datos.model_dump())
    db.add(libro)
    db.commit()
    db.refresh(libro)  # trae el id que generó la base
    return libro


@app.get("/libros/{id}", response_model=Libro)
def obtener_libro(id: int, db: Db):
    return buscar_o_404(db, id)


@app.put("/libros/{id}", response_model=Libro)
def reemplazar_libro(id: int, datos: LibroCrear, db: Db):
    libro = buscar_o_404(db, id)
    if existe_duplicado(db, datos.titulo, datos.autor, excluir_id=id):
        raise error_duplicado()

    for campo, valor in datos.model_dump().items():
        setattr(libro, campo, valor)
    db.commit()
    db.refresh(libro)
    return libro


@app.patch("/libros/{id}", response_model=Libro)
def actualizar_libro(id: int, datos: LibroActualizar, db: Db):
    libro = buscar_o_404(db, id)
    # Solo los campos que mandó el cliente (y que no vienen en null).
    cambios = datos.model_dump(exclude_unset=True, exclude_none=True)

    titulo = cambios.get("titulo", libro.titulo)
    autor = cambios.get("autor", libro.autor)
    if existe_duplicado(db, titulo, autor, excluir_id=id):
        raise error_duplicado()

    for campo, valor in cambios.items():
        setattr(libro, campo, valor)
    db.commit()
    db.refresh(libro)
    return libro


@app.delete("/libros/{id}", status_code=204)
def borrar_libro(id: int, db: Db):
    libro = buscar_o_404(db, id)
    db.delete(libro)
    db.commit()
