"""Pasa los libros de la version vieja (datos/libros.json) a la base de datos.

Uso (una sola vez):  python importar_json.py
"""

import json
from pathlib import Path

from database import Base, SessionLocal, engine
from models import LibroDB

ARCHIVO = Path(__file__).parent / "datos" / "libros.json"


def main() -> None:
    if not ARCHIVO.exists():
        print(f"No encontre {ARCHIVO}, no hay nada para importar.")
        return

    libros = json.loads(ARCHIVO.read_text(encoding="utf-8"))
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        for libro in libros:
            libro.pop("id", None)  # la base genera ids nuevos
            db.add(LibroDB(**libro))
        db.commit()

    print(f"Importados {len(libros)} libros.")


if __name__ == "__main__":
    main()
