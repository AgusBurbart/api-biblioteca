# API de la Biblioteca

[![CI](https://github.com/AgusBurbart/api-biblioteca/actions/workflows/ci.yml/badge.svg)](https://github.com/AgusBurbart/api-biblioteca/actions/workflows/ci.yml)

API REST para gestionar el catálogo de una biblioteca. Permite crear, listar, editar y borrar libros, y también filtrar, paginar y buscar por texto.

Hecha con **Python, FastAPI y SQLAlchemy**. Guarda los datos en SQLite cuando corre en tu máquina y en PostgreSQL cuando está publicada. Tiene tests automáticos que corren en cada push.

## Instalación

Requisitos: Python 3.10 o más nuevo.

```bash
git clone https://github.com/AgusBurbart/api-biblioteca.git
cd api-biblioteca
python -m venv .venv
```

Activar el entorno virtual:

```bash
# Windows
.venv\Scripts\activate
# Linux / Mac
source .venv/bin/activate
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

## Uso

```bash
uvicorn main:app --reload
```

La API queda en `http://localhost:8000`. En `http://localhost:8000/docs` está la documentación interactiva: ahí podés probar todos los endpoints desde el navegador.

Ejemplo: crear un libro

```bash
curl -X POST http://localhost:8000/libros \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Ficciones", "autor": "Jorge Luis Borges", "anio": 1944}'
```

```json
{"titulo": "Ficciones", "autor": "Jorge Luis Borges", "anio": 1944, "disponible": true, "id": 1}
```

### Endpoints

| Método | Ruta | Qué hace |
|---|---|---|
| `GET` | `/libros` | Lista libros. Filtros opcionales: `autor`, `disponible`. Paginación: `desde`, `limite` (máx. 100) |
| `GET` | `/libros/buscar?texto=...` | Busca el texto en el título o el autor, sin distinguir mayúsculas |
| `GET` | `/libros/{id}` | Devuelve un libro (404 si no existe) |
| `POST` | `/libros` | Crea un libro (409 si ya hay uno con el mismo título y autor) |
| `PUT` | `/libros/{id}` | Reemplaza todos los datos de un libro |
| `PATCH` | `/libros/{id}` | Cambia solo los campos enviados |
| `DELETE` | `/libros/{id}` | Borra un libro (204) |

Validaciones: el título tiene que tener entre 3 y 100 caracteres, el autor entre 3 y 60 y el año tiene que estar entre 1000 y 2100. Si algo no cumple, la API responde 422.

## Configuración

| Variable | Obligatoria | Default | Descripción |
|---|---|---|---|
| `DATABASE_URL` | no | `sqlite:///./biblioteca.db` | Conexión a la base. Para PostgreSQL: `postgresql://usuario:clave@host:5432/base` |
| `PORT` | no | `8000` | Puerto, solo cuando corre con Docker |

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

Los tests usan una base en memoria, así que no tocan tus datos. Para revisar el estilo del código: `ruff check .`

Cada push y cada pull request corre los tests y el linter con GitHub Actions (`.github/workflows/ci.yml`). También verifica que la imagen de Docker se construya.

## Docker

```bash
docker build -t api-biblioteca .
docker run -p 8000:8000 api-biblioteca
```

## Deploy

El archivo `render.yaml` publica la API en [Render](https://render.com) junto con una base PostgreSQL. En Render elegí **New > Blueprint** y conectá este repositorio.

## Estructura

```
main.py           endpoints de la API
schemas.py        qué datos entran y salen (validación con Pydantic)
models.py         tabla de la base de datos (SQLAlchemy)
database.py       conexión a la base
importar_json.py  pasa los datos de la versión anterior (datos/libros.json) a la base
tests/            tests con pytest
```

## Decisiones

- **SQLAlchemy en lugar de un archivo JSON.** Con JSON, cada cambio reescribía el archivo entero y dos pedidos al mismo tiempo podían pisarse. Con una base, los filtros y la paginación los resuelve la base de datos.
- **SQLite en local y PostgreSQL en producción.** Así no hace falta instalar nada para probar la API, y el código es el mismo en los dos casos. Lo único que cambia es `DATABASE_URL`.
- **Duplicados.** Se chequean sin distinguir mayúsculas, tanto al crear como al editar.
