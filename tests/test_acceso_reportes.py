import csv
import sqlite3
from io import StringIO

from conftest import iniciar_sesion, token


def test_protege_pedidos_y_reportes(entorno):
    app, base_datos = entorno
    cliente = app.test_client()

    for ruta in ("/", "/reportes", "/reportes/ganancias.csv", "/reportes/productos.csv"):
        assert cliente.get(ruta).location == "/login"
    assert cliente.post("/pedidos").location == "/login"
    assert iniciar_sesion(cliente, "clave incorrecta").status_code == 401
    assert iniciar_sesion(cliente).location == "/"

    pagina = cliente.get("/")
    assert pagina.status_code == 200
    assert pagina.headers["Cache-Control"] == "no-store"
    assert cliente.post("/logout").status_code == 400
    assert cliente.post("/logout", data={"csrf": token(cliente)}).location == "/login"
    assert cliente.get("/reportes").location == "/login"

    with sqlite3.connect(base_datos) as conexion:
        clave_guardada = conexion.execute("SELECT clave_hash FROM usuarios").fetchone()[0]
    assert clave_guardada != "Clave-de-pruebas"


def leer_csv(respuesta):
    assert respuesta.status_code == 200
    assert respuesta.headers["Content-Disposition"].startswith("attachment;")
    contenido = respuesta.data.decode("utf-8-sig")
    return list(csv.reader(StringIO(contenido), delimiter=";"))


def test_reportes_suman_entregas_y_permiten_completar_datos(
    entorno, cliente_autenticado,
):
    _, base_datos = entorno
    cliente = cliente_autenticado
    with sqlite3.connect(base_datos) as conexion:
        conexion.executemany("""
            INSERT INTO pedidos (articulo, cantidad, fecha_entrega, estado, costo_unitario, precio_unitario)
            VALUES (?, ?, '2026-11-27', ?, ?, ?)
        """, [
            ("Cuadernos", 2, "entregado", 2000, 3500),
            ("CUADERNOS", 3, "pendiente", 1700, 4000),
            ("Cuadernos", 1, "entregado", None, None),
            ("=Lapiceros", 2, "pendiente", 200, 300),
        ])

    assert "$ 3.000 COP" in cliente.get("/reportes").get_data(as_text=True)
    ganancias = leer_csv(cliente.get("/reportes/ganancias.csv"))
    assert ganancias[1] == ["Cuadernos", "2", "1", "7000", "4000", "3000"]
    productos = leer_csv(cliente.get("/reportes/productos.csv"))
    assert ["Cuadernos", "3", "3"] in productos
    assert ["'=Lapiceros", "2", "0"] in productos

    assert "Completar precios del pedido #3" in cliente.get("/pedidos/3/editar").get_data(as_text=True)
    datos = {"csrf": token(cliente), "costo_unitario": "5000", "precio_unitario": "4000"}
    assert cliente.post("/pedidos/3/editar", data=datos).status_code == 303
    assert cliente.post("/pedidos/3/editar", data=datos).status_code == 409
    ganancias = leer_csv(cliente.get("/reportes/ganancias.csv"))
    assert ganancias[-1] == ["TOTAL", "3", "0", "11000", "9000", "2000"]
