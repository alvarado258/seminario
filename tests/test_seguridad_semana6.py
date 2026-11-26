import sqlite3
from contextlib import closing

import pytest

from conftest import token


@pytest.mark.parametrize(
    "ruta", ["/pedidos", "/pedidos/1/editar", "/pedidos/1/entregar", "/pedidos/1/eliminar"],
)
def test_cambios_de_pedidos_exigen_sesion(entorno, ruta):
    app, base_datos = entorno
    respuesta = app.test_client().post(ruta)

    assert respuesta.status_code == 303
    assert respuesta.location == "/login"
    with closing(sqlite3.connect(base_datos)) as conexion:
        assert conexion.execute("SELECT COUNT(*) FROM pedidos").fetchone() == (0,)


def test_formulario_protegido_exige_token(cliente_autenticado):
    respuesta = cliente_autenticado.post("/pedidos", data={"articulo": "Cuadernos"})

    assert respuesta.status_code == 400
    assert "El formulario caducó" in respuesta.text


def test_solo_se_aceptan_hosts_locales(entorno):
    app, _ = entorno
    cliente = app.test_client()

    assert cliente.get("/login", base_url="http://127.0.0.1:8000").status_code == 200
    assert cliente.get("/login", base_url="http://fuera.example").status_code == 400


def test_limita_el_tamano_del_formulario(cliente_autenticado):
    respuesta = cliente_autenticado.post(
        "/pedidos", data={"articulo": "a" * (33 * 1024), "csrf": token(cliente_autenticado)},
    )

    assert respuesta.status_code == 413
