# API de la Biblioteca

API REST hecha con FastAPI para gestionar libros: crear, listar,
actualizar, borrar, filtrar, paginar y buscar. Los datos se guardan
en `datos/libros.json`.

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Cómo correr

```bash
uvicorn main:app --reload
```