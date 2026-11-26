import sqlite3
from contextlib import closing

import pytest

from conftest import token


@pytest.mark.parametrize(
    "ruta",
    ["/pedidos", "/pedidos/1/editar", "/pedidos/1/entregar", "/pedidos/1/eliminar"],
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
        "/pedidos",
        data={"articulo": "a" * (33 * 1024), "csrf": token(cliente_autenticado)},
    )

    assert respuesta.status_code == 413


def test_sesion_se_invalida_si_se_recrea_la_cuenta(entorno, cliente_autenticado):
    app, base_datos = entorno
    with closing(sqlite3.connect(base_datos)) as conexion, conexion:
        id_anterior = conexion.execute("SELECT id FROM usuarios").fetchone()[0]
        conexion.execute("DELETE FROM usuarios")
    resultado = app.test_cli_runner().invoke(
        args=["crear-usuario", "--usuario", "pruebas"],
        input="Otra-clave-de-pruebas\nOtra-clave-de-pruebas\n",
    )
    assert resultado.exit_code == 0, resultado.output
    with closing(sqlite3.connect(base_datos)) as conexion:
        assert conexion.execute("SELECT id FROM usuarios").fetchone() == (id_anterior,)

    respuesta = cliente_autenticado.get("/reportes/productos.csv")

    assert respuesta.status_code == 303
    assert respuesta.location == "/login"
    with cliente_autenticado.session_transaction() as sesion:
        assert "usuario_id" not in sesion


def test_creacion_de_cuenta_solicita_clave_sin_eco(entorno):
    app, base_datos = entorno
    clave_de_prueba = "Solo-para-pruebas-de-CLI"
    resultado = app.test_cli_runner().invoke(
        args=["crear-usuario", "--usuario", "tienda02"],
        input=f"{clave_de_prueba}\n{clave_de_prueba}\n",
    )

    assert resultado.exit_code == 0, resultado.output
    assert clave_de_prueba not in resultado.output
    with closing(sqlite3.connect(base_datos)) as conexion:
        clave_hash = conexion.execute(
            "SELECT clave_hash FROM usuarios WHERE nombre = ?",
            ("tienda02",),
        ).fetchone()[0]
    assert clave_hash.startswith("scrypt:")
    assert clave_hash != clave_de_prueba
