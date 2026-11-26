import csv
from contextlib import closing
from io import StringIO

from flask import Response, abort, render_template

CAMPOS_PRODUCTOS = ("articulo", "pendientes", "entregadas")
CAMPOS_GANANCIAS = ("articulo", "reportadas", "sin_precios", "ventas", "costo", "ganancia")


def resumir(pedidos):
    """Agrupa filas válidas de pedidos por artículo y devuelve los totales.

    Recibe filas con las claves del esquema de pedidos. Las entregas con
    importes faltantes se cuentan aparte. Lanza KeyError si falta una clave.
    """
    productos = {}
    for pedido in pedidos:
        articulo = " ".join(pedido["articulo"].split())
        clave = articulo.casefold()
        fila = productos.setdefault(
            clave,
            {
                "articulo": articulo,
                "pendientes": 0,
                "entregadas": 0,
                "reportadas": 0,
                "sin_precios": 0,
                "ventas": 0,
                "costo": 0,
                "ganancia": 0,
            },
        )
        cantidad = pedido["cantidad"]
        if pedido["estado"] == "pendiente":
            fila["pendientes"] += cantidad
            continue

        fila["entregadas"] += cantidad
        if pedido["costo_unitario"] is None or pedido["precio_unitario"] is None:
            fila["sin_precios"] += cantidad
            continue

        fila["reportadas"] += cantidad
        fila["ventas"] += cantidad * pedido["precio_unitario"]
        fila["costo"] += cantidad * pedido["costo_unitario"]
        fila["ganancia"] = fila["ventas"] - fila["costo"]

    return [productos[clave] for clave in sorted(productos)]


def escapar_celda(valor):
    if isinstance(valor, str) and valor.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + valor
    return valor


def configurar_reportes(app, conectar):
    """Registra las rutas HTML y CSV en app. No devuelve un valor."""

    def cargar_reportes():
        with closing(conectar()) as conexion:
            pedidos = conexion.execute("""
                SELECT articulo, cantidad, estado, costo_unitario, precio_unitario
                FROM pedidos ORDER BY id
            """).fetchall()
        productos = resumir(pedidos)
        ganancias = [fila for fila in productos if fila["entregadas"]]
        return productos, ganancias

    @app.template_filter("pesos")
    def pesos(valor):
        return f"{valor:,}".replace(",", ".")

    @app.get("/reportes")
    def reportes():
        productos, ganancias = cargar_reportes()
        totales = {campo: sum(fila[campo] for fila in ganancias) for campo in CAMPOS_GANANCIAS[1:]}
        return render_template(
            "reportes.html", productos=productos, ganancias=ganancias, totales=totales
        )

    @app.get("/reportes/<tipo>.csv")
    def descargar_reporte(tipo):
        """Devuelve un CSV de productos o ganancias. Aborta 404 si no existe el tipo."""
        if tipo not in ("productos", "ganancias"):
            abort(404)

        productos, ganancias = cargar_reportes()
        if tipo == "productos":
            campos, filas = CAMPOS_PRODUCTOS, productos
            encabezado = ("Producto", "Unidades pendientes", "Unidades entregadas")
        else:
            campos, filas = CAMPOS_GANANCIAS, ganancias
            encabezado = (
                "Producto",
                "Unidades con precios",
                "Unidades sin precios",
                "Ventas (COP)",
                "Costo (COP)",
                "Ganancia bruta (COP)",
            )

        contenido = StringIO()
        escritor = csv.writer(contenido, delimiter=";")
        escritor.writerow(encabezado)
        for fila in filas:
            escritor.writerow([escapar_celda(fila[campo]) for campo in campos])
        if tipo == "ganancias":
            totales = [sum(fila[campo] for fila in filas) for campo in campos[1:]]
            escritor.writerow(["TOTAL", *totales])
        return Response(
            contenido.getvalue().encode("utf-8-sig"),
            mimetype="text/csv",
            headers={"Content-Disposition": f'attachment; filename="reporte_{tipo}.csv"'},
        )
