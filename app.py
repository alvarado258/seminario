import secrets
import sqlite3
from collections.abc import Mapping
from contextlib import closing
from datetime import date
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, url_for

from auth import configurar_acceso
from informes import configurar_reportes

ESTADOS = ("pendiente", "entregado")
CANTIDAD_MAXIMA = 2_147_483_647
CAMPOS_PEDIDO = ("articulo", "cantidad", "fecha_entrega", "costo_unitario", "precio_unitario")


def crear_app(configuracion=None):
    app = Flask(__name__)
    app.config["BASE_DATOS"] = Path(app.instance_path) / "pedidos.sqlite3"
    app.config["SECRET_KEY"] = secrets.token_hex(32)
    app.config["SESSION_COOKIE_NAME"] = "pedidos_sesion"
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["TRUSTED_HOSTS"] = ["127.0.0.1", "localhost", "[::1]"]
    app.config["MAX_CONTENT_LENGTH"] = 32 * 1024
    if configuracion is not None:
        app.config.update(configuracion)

    base_datos = Path(app.config["BASE_DATOS"])
    base_datos.parent.mkdir(parents=True, exist_ok=True)

    def conectar():
        conexion = sqlite3.connect(base_datos)
        conexion.row_factory = sqlite3.Row
        return conexion

    with closing(conectar()) as conexion, conexion:
        conexion.execute("BEGIN IMMEDIATE")
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                articulo TEXT NOT NULL CHECK (length(trim(articulo)) BETWEEN 1 AND 120),
                cantidad INTEGER NOT NULL CHECK (cantidad > 0),
                fecha_entrega TEXT NOT NULL,
                estado TEXT NOT NULL DEFAULT 'pendiente'
                    CHECK (estado IN ('pendiente', 'entregado'))
            )
        """)

        columnas = {fila["name"] for fila in conexion.execute("PRAGMA table_info(pedidos)")}
        for columna in ("costo_unitario", "precio_unitario"):
            if columna not in columnas:
                conexion.execute(
                    f"ALTER TABLE pedidos ADD COLUMN {columna} INTEGER CHECK ({columna} >= 0)"
                )

    configurar_acceso(app, conectar)
    configurar_reportes(app, conectar)

    def estado_del_filtro():
        estado = request.values.get("estado", "")
        return estado if estado in ESTADOS else ""

    def mostrar_pagina(estado, pedido=None, datos=None, error=None):
        consulta = "SELECT * FROM pedidos"
        parametros = ()
        if estado:
            consulta += " WHERE estado = ?"
            parametros = (estado,)
        consulta += " ORDER BY fecha_entrega, id"

        with closing(conectar()) as conexion:
            pedidos = conexion.execute(consulta, parametros).fetchall()

        return render_template(
            "pedidos.html", pedidos=pedidos, estado=estado, pedido=pedido,
            datos=datos or {}, error=error, cantidad_maxima=CANTIDAD_MAXIMA,
        )

    @app.get("/")
    def inicio():
        return mostrar_pagina(estado_del_filtro())

    @app.route("/pedidos/<int:pedido_id>/editar", methods=["GET", "POST"])
    @app.post("/pedidos")
    def guardar(pedido_id=None):
        estado = estado_del_filtro()
        pedido = None
        solo_precios = False
        if pedido_id is not None:
            with closing(conectar()) as conexion:
                pedido = conexion.execute(
                    "SELECT * FROM pedidos WHERE id = ?", (pedido_id,)
                ).fetchone()
            if pedido is None:
                abort(404)
            solo_precios = pedido["estado"] == "entregado"
            if solo_precios and pedido["costo_unitario"] is not None and pedido["precio_unitario"] is not None:
                return mostrar_pagina(estado, error="Solo se pueden editar los pedidos pendientes."), 409

        if request.method == "GET":
            return mostrar_pagina(estado, pedido, dict(pedido))

        datos = {
            campo: request.form.get(campo, "").strip()
            for campo in CAMPOS_PEDIDO
        }
        try:
            with closing(conectar()) as conexion, conexion:
                if pedido_id is None:
                    registrar_pedido(conexion, datos)
                elif solo_precios:
                    costo, precio = validar_precios(datos)
                    resultado = conexion.execute(
                        "UPDATE pedidos SET costo_unitario = COALESCE(costo_unitario, ?), "
                        "precio_unitario = COALESCE(precio_unitario, ?) "
                        "WHERE id = ? AND estado = 'entregado' "
                        "AND (costo_unitario IS NULL OR precio_unitario IS NULL)",
                        (costo, precio, pedido_id),
                    )
                else:
                    costo, precio = validar_precios(datos)
                    articulo, cantidad, fecha_entrega = validar(datos)
                    resultado = conexion.execute(
                        "UPDATE pedidos SET articulo = ?, cantidad = ?, fecha_entrega = ?, "
                        "costo_unitario = ?, precio_unitario = ? WHERE id = ? AND estado = 'pendiente'",
                        (articulo, cantidad, fecha_entrega, costo, precio, pedido_id),
                    )
        except ValueError as error:
            if solo_precios:
                for campo in ("articulo", "cantidad", "fecha_entrega"):
                    datos[campo] = pedido[campo]
            return mostrar_pagina(estado, pedido, datos, str(error)), 400

        if pedido_id is not None and resultado.rowcount == 0:
            return mostrar_pagina(estado, error="El pedido cambió. Revisa el listado antes de editarlo."), 409
        return redirect(url_for("inicio", estado=estado), code=303)

    @app.post("/pedidos/<int:pedido_id>/entregar")
    def entregar(pedido_id):
        with closing(conectar()) as conexion, conexion:
            resultado = conexion.execute(
                "UPDATE pedidos SET estado = 'entregado' WHERE id = ? AND estado = 'pendiente'",
                (pedido_id,),
            )
        estado = estado_del_filtro()
        if resultado.rowcount == 0:
            return mostrar_pagina(estado, error="El pedido ya no está pendiente."), 409
        return redirect(url_for("inicio", estado=estado), code=303)

    @app.post("/pedidos/<int:pedido_id>/eliminar")
    def eliminar(pedido_id):
        with closing(conectar()) as conexion, conexion:
            resultado = conexion.execute(
                "DELETE FROM pedidos WHERE id = ? AND estado = 'pendiente'", (pedido_id,)
            )
        estado = estado_del_filtro()
        if resultado.rowcount == 0:
            return mostrar_pagina(estado, error="Solo se pueden eliminar los pedidos pendientes."), 409
        return redirect(url_for("inicio", estado=estado), code=303)

    @app.template_filter("fecha_local")
    def fecha_local(valor):
        return date.fromisoformat(valor).strftime("%d/%m/%Y")

    return app


def registrar_pedido(
    conexion: sqlite3.Connection, datos: Mapping[str, str]
) -> int:
    datos_registro = {campo: datos.get(campo, "").strip() for campo in CAMPOS_PEDIDO}
    costo, precio = validar_precios(datos_registro)
    articulo, cantidad, fecha_entrega = validar(datos_registro)
    resultado = conexion.execute(
        """
        INSERT INTO pedidos (articulo, cantidad, fecha_entrega, costo_unitario, precio_unitario)
        VALUES (?, ?, ?, ?, ?)
        """,
        (articulo, cantidad, fecha_entrega, costo, precio),
    )
    id_insertado = resultado.lastrowid
    assert id_insertado is not None
    return id_insertado


def validar_precios(datos):
    try:
        costo = int(datos["costo_unitario"])
        precio = int(datos["precio_unitario"])
    except ValueError:
        raise ValueError("Ingresa el costo y el precio unitarios en pesos enteros.") from None
    if not (0 <= costo <= CANTIDAD_MAXIMA and 0 <= precio <= CANTIDAD_MAXIMA):
        raise ValueError("El costo y el precio deben estar entre 0 y 2.147.483.647 pesos.")
    return costo, precio


def validar(datos):
    articulo = datos["articulo"]
    if not 1 <= len(articulo) <= 120:
        raise ValueError("Escribe una descripción de 1 a 120 caracteres.")

    try:
        cantidad = int(datos["cantidad"])
    except ValueError:
        raise ValueError("Escribe una cantidad entera mayor que cero.") from None
    if not 1 <= cantidad <= CANTIDAD_MAXIMA:
        raise ValueError(f"La cantidad debe estar entre 1 y {CANTIDAD_MAXIMA:,}.".replace(",", "."))

    try:
        fecha = date.fromisoformat(datos["fecha_entrega"])
    except ValueError:
        raise ValueError("Selecciona una fecha de entrega válida.") from None

    return articulo, cantidad, fecha.isoformat()


if __name__ == "__main__":
    crear_app().run(host="127.0.0.1", port=8000)
