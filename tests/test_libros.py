def test_raiz(client):
    respuesta = client.get("/")
    assert respuesta.status_code == 200
    assert respuesta.json()["documentacion"] == "/docs"


# ---------- Crear ----------


def test_crear_libro(client):
    respuesta = client.post(
        "/libros",
        json={"titulo": "Ficciones", "autor": "Jorge Luis Borges", "anio": 1944},
    )
    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos["id"] == 1
    assert datos["titulo"] == "Ficciones"
    assert datos["disponible"] is True  # valor por defecto


def test_crear_duplicado_devuelve_409(client, libro):
    # Mismo titulo y autor, con otras mayusculas
    respuesta = client.post(
        "/libros",
        json={"titulo": "RAYUELA", "autor": "julio cortázar", "anio": 1963},
    )
    assert respuesta.status_code == 409


def test_crear_con_datos_invalidos_devuelve_422(client):
    respuesta = client.post("/libros", json={"titulo": "ab", "autor": "Autor", "anio": 50})
    assert respuesta.status_code == 422


# ---------- Leer ----------


def test_obtener_libro(client, libro):
    respuesta = client.get(f"/libros/{libro['id']}")
    assert respuesta.status_code == 200
    assert respuesta.json() == libro


def test_obtener_libro_inexistente_devuelve_404(client):
    assert client.get("/libros/999").status_code == 404


def test_listar_filtra_por_autor_y_disponible(client):
    client.post("/libros", json={"titulo": "Ficciones", "autor": "Borges", "anio": 1944})
    client.post("/libros", json={"titulo": "El Aleph", "autor": "Borges", "anio": 1949, "disponible": False})
    client.post("/libros", json={"titulo": "Rayuela", "autor": "Cortázar", "anio": 1963})

    assert len(client.get("/libros", params={"autor": "borges"}).json()) == 2

    disponibles = client.get("/libros", params={"autor": "Borges", "disponible": True}).json()
    assert [x["titulo"] for x in disponibles] == ["Ficciones"]


def test_listar_paginado(client):
    for i in range(5):
        client.post("/libros", json={"titulo": f"Libro {i}", "autor": "Autor", "anio": 2000})

    pagina = client.get("/libros", params={"desde": 2, "limite": 2}).json()
    assert [x["titulo"] for x in pagina] == ["Libro 2", "Libro 3"]


def test_listar_con_limite_invalido_devuelve_422(client):
    assert client.get("/libros", params={"limite": 0}).status_code == 422
    assert client.get("/libros", params={"desde": -1}).status_code == 422


def test_buscar_por_titulo_o_autor(client, libro):
    assert len(client.get("/libros/buscar", params={"texto": "rayu"}).json()) == 1
    assert len(client.get("/libros/buscar", params={"texto": "CORTÁZAR"}).json()) == 1
    assert client.get("/libros/buscar", params={"texto": "zzz"}).json() == []


# ---------- Actualizar ----------


def test_reemplazar_libro(client, libro):
    respuesta = client.put(
        f"/libros/{libro['id']}",
        json={"titulo": "Rayuela (edición nueva)", "autor": "Julio Cortázar", "anio": 2013},
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["anio"] == 2013


def test_actualizar_parcialmente(client, libro):
    respuesta = client.patch(f"/libros/{libro['id']}", json={"disponible": False})
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["disponible"] is False
    assert datos["titulo"] == "Rayuela"  # lo demas no cambia


def test_actualizar_a_un_duplicado_devuelve_409(client, libro):
    otro = client.post(
        "/libros", json={"titulo": "Bestiario", "autor": "Julio Cortázar", "anio": 1951}
    ).json()
    respuesta = client.patch(f"/libros/{otro['id']}", json={"titulo": "Rayuela"})
    assert respuesta.status_code == 409


def test_actualizar_inexistente_devuelve_404(client):
    assert client.patch("/libros/999", json={"anio": 2000}).status_code == 404


# ---------- Borrar ----------


def test_borrar_libro(client, libro):
    assert client.delete(f"/libros/{libro['id']}").status_code == 204
    assert client.get(f"/libros/{libro['id']}").status_code == 404


def test_borrar_inexistente_devuelve_404(client):
    assert client.delete("/libros/999").status_code == 404
