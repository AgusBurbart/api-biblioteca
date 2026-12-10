"""Conexión a la base de datos con SQLAlchemy.

Por defecto usa SQLite (un archivo local `biblioteca.db`), así no hace falta
instalar nada para probar la API. En producción se le pasa otra base
(por ejemplo PostgreSQL) con la variable de entorno DATABASE_URL.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./biblioteca.db")

# Render y otros servicios dan la URL como "postgres://..." o "postgresql://...".
# Le indicamos a SQLAlchemy que use el driver psycopg (versión 3).
for prefijo in ("postgres://", "postgresql://"):
    if DATABASE_URL.startswith(prefijo):
        DATABASE_URL = DATABASE_URL.replace(prefijo, "postgresql+psycopg://", 1)

# SQLite no deja usar la misma conexión desde varios hilos por defecto,
# y FastAPI atiende pedidos en hilos distintos.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Clase base de la que heredan todas las tablas."""


def get_db():
    """Abre una sesión por pedido y la cierra al terminar.

    FastAPI la usa como dependencia: cada endpoint que pide `db` recibe
    una sesión nueva, y gracias al `finally` siempre se cierra.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
