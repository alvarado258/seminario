import sqlite3
from contextlib import closing

import pytest

import app
from conftest import token


@pytest.fixture
def datos_pedido():
    return {
        "articulo": "Cuadernos",
        "cantidad": "6",
        "fecha_entrega": "2026-11-28",
        "costo_unitario": "2000",
        "precio_unitario": "3500",
    }


@pytest.fixture
def conexion(tmp_path):
    ruta = tmp_path / "pedidos.sqlite3"
    app.crear_app({"TESTING": True, "BASE_DATOS": ruta})
    with closing(sqlite3.connect(ruta)) as base:
        yield base


def consultar_pedido(conexion, pedido_id):
    return conexion.execute(
        """
        SELECT articulo, cantidad, fecha_entrega, costo_unitario, precio_unitario, estado
        FROM pedidos WHERE id = ?
        """,
        (pedido_id,),
    ).fetchone()


def test_registra_el_pedido_normal_como_pendiente(conexion, datos_pedido):
    pedido_id = app.registrar_pedido(conexion, datos_pedido)

    assert isinstance(pedido_id, int)
    assert consultar_pedido(conexion, pedido_id) == (
        "Cuadernos", 6, "2026-11-28", 2000, 3500, "pendiente",
    )


def test_dos_pedidos_validos_reciben_id_distinto(conexion, datos_pedido):
    primer_id = app.registrar_pedido(conexion, datos_pedido)
    segundo_id = app.registrar_pedido(conexion, {**datos_pedido, "articulo": "Lápices"})

    assert primer_id != segundo_id
    assert consultar_pedido(conexion, primer_id)[0] == "Cuadernos"
    assert consultar_pedido(conexion, segundo_id)[0] == "Lápices"


def test_admite_el_minimo_de_una_unidad(conexion, datos_pedido):
    pedido_id = app.registrar_pedido(conexion, {**datos_pedido, "cantidad": "1"})

    assert consultar_pedido(conexion, pedido_id)[1] == 1


def test_admite_la_cantidad_maxima(conexion, datos_pedido):
    pedido_id = app.registrar_pedido(conexion, {**datos_pedido, "cantidad": "2147483647"})

    assert consultar_pedido(conexion, pedido_id)[1] == 2_147_483_647


def test_admite_importes_en_cero(conexion, datos_pedido):
    pedido_id = app.registrar_pedido(
        conexion, {**datos_pedido, "costo_unitario": "0", "precio_unitario": "0"},
    )

    assert consultar_pedido(conexion, pedido_id)[3:5] == (0, 0)


def test_recorta_espacios_en_los_campos(conexion, datos_pedido):
    datos = {campo: f"  {valor}  " for campo, valor in datos_pedido.items()}
    pedido_id = app.registrar_pedido(conexion, datos)

    assert consultar_pedido(conexion, pedido_id)[:3] == ("Cuadernos", 6, "2026-11-28")


def test_rechaza_cantidad_cero_sin_insertar(conexion, datos_pedido):
    with pytest.raises(ValueError, match="cantidad"):
        app.registrar_pedido(conexion, {**datos_pedido, "cantidad": "0"})

    assert conexion.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0] == 0


def test_rechaza_un_campo_obligatorio_ausente(conexion, datos_pedido):
    del datos_pedido["fecha_entrega"]

    with pytest.raises(ValueError, match="fecha"):
        app.registrar_pedido(conexion, datos_pedido)

    assert conexion.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0] == 0


def test_formulario_muestra_el_pedido_pendiente(cliente_autenticado, datos_pedido):
    respuesta = cliente_autenticado.post(
        "/pedidos", data={**datos_pedido, "csrf": token(cliente_autenticado)},
        follow_redirects=True,
    )

    assert respuesta.history[0].status_code == 303
    assert respuesta.status_code == 200
    assert "Cuadernos" in respuesta.text
    assert "28/11/2026" in respuesta.text
    assert "Pendiente</span>" in respuesta.text
