import sqlite3

from conftest import token


def registrar(cliente, cantidad="6"):
    return cliente.post("/pedidos", data={
        "articulo": "Cuadernos cuadriculados",
        "cantidad": cantidad,
        "fecha_entrega": "2026-11-27",
        "costo_unitario": "2000",
        "precio_unitario": "3500",
        "csrf": token(cliente),
    })


def consultar(base_datos, consulta):
    with sqlite3.connect(base_datos) as conexion:
        return conexion.execute(consulta).fetchall()


def test_rechaza_cantidad_cero(entorno, cliente_autenticado):
    _, base_datos = entorno
    cliente = cliente_autenticado

    respuesta = registrar(cliente, cantidad="0")

    assert respuesta.status_code == 400
    assert consultar(base_datos, "SELECT id FROM pedidos") == []


def test_guarda_la_nueva_fecha(entorno, cliente_autenticado):
    _, base_datos = entorno
    cliente = cliente_autenticado
    assert registrar(cliente).status_code == 303

    respuesta = cliente.post("/pedidos/1/editar", data={
        "articulo": "Cuadernos cuadriculados",
        "cantidad": "6",
        "fecha_entrega": "2026-11-28",
        "costo_unitario": "2000",
        "precio_unitario": "3500",
        "csrf": token(cliente),
    }, follow_redirects=True)

    assert respuesta.status_code == 200
    assert "28/11/2026" in respuesta.get_data(as_text=True)
    assert consultar(base_datos, "SELECT fecha_entrega FROM pedidos") == [("2026-11-28",)]


def test_conserva_el_pedido_entregado(entorno, cliente_autenticado):
    _, base_datos = entorno
    cliente = cliente_autenticado
    assert registrar(cliente).status_code == 303
    assert cliente.post("/pedidos/1/entregar", data={"csrf": token(cliente)}).status_code == 303

    respuesta = cliente.post("/pedidos/1/eliminar", data={"csrf": token(cliente)})

    assert respuesta.status_code == 409
    assert consultar(base_datos, "SELECT estado FROM pedidos WHERE id = 1") == [("entregado",)]
