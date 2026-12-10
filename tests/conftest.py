"""Configuración compartida de los tests.

Cada test corre contra una base SQLite en memoria, nueva y vacía,
así los tests no tocan tu base real ni dependen unos de otros.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",  # en memoria
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # misma conexión para todo el test
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False)
    Base.metadata.create_all(bind=engine)

    def get_db_de_prueba():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    # Reemplaza la base real por la de prueba mientras dura el test.
    app.dependency_overrides[get_db] = get_db_de_prueba
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def libro(client):
    """Crea un libro de ejemplo y lo devuelve."""
    respuesta = client.post(
        "/libros",
        json={"titulo": "Rayuela", "autor": "Julio Cortázar", "anio": 1963},
    )
    return respuesta.json()
