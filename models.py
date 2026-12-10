"""Tablas de la base de datos.

Ojo con la diferencia:
- `models.py` define cómo se GUARDA un libro (tabla de la base).
- `schemas.py` define qué DATOS entran y salen de la API (validación).
"""

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class LibroDB(Base):
    __tablename__ = "libros"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    titulo: Mapped[str] = mapped_column(String(100), index=True)
    autor: Mapped[str] = mapped_column(String(60), index=True)
    anio: Mapped[int] = mapped_column(Integer)
    disponible: Mapped[bool] = mapped_column(Boolean, default=True)
