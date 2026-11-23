import json
from pathlib import Path

CARPETA_DATOS = Path(__file__).parent / "datos"
ARCHIVO = CARPETA_DATOS / "libros.json"


def cargar() -> list[dict]:
    try:
        with open(ARCHIVO, encoding="utf-8") as f:
            datos = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

    if not isinstance(datos, list):
        return []
    return datos


def guardar(libros: list[dict]) -> None:
    CARPETA_DATOS.mkdir(exist_ok=True)
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(libros, f, ensure_ascii=False, indent=2)