"""Comprueba el respaldo y la recuperación de un pedido ficticio."""

import csv
import sqlite3
from contextlib import closing
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from app import crear_app, registrar_pedido


def verificar(directorio: Path) -> None:
    """Crea un pedido, comprueba el respaldo y consulta el CSV tras restaurarlo."""
    original = directorio / "original.sqlite3"
    respaldo = directorio / "respaldo.sqlite3"
    restaurada = directorio / "restaurada.sqlite3"
    aplicacion = crear_app({"TESTING": True, "BASE_DATOS": original})
    # Credencial de una cuenta ficticia en una base temporal.
    clave = "Cuenta-de-demostracion-10"  # noqa: S105
    resultado = aplicacion.test_cli_runner().invoke(
        args=["crear-usuario", "--usuario", "operador_demo"], input=f"{clave}\n{clave}\n"
    )
    if resultado.exit_code != 0:
        raise RuntimeError("No se pudo crear la cuenta ficticia.")

    with closing(sqlite3.connect(original)) as origen, origen:
        identificador = registrar_pedido(origen, {
            "articulo": "Cuaderno demo",
            "cantidad": "2",
            "fecha_entrega": "2026-12-05",
            "costo_unitario": "2000",
            "precio_unitario": "3500",
        })
        origen.execute("UPDATE pedidos SET estado = 'entregado' WHERE id = ?", (identificador,))

    with closing(sqlite3.connect(original)) as origen:
        with closing(sqlite3.connect(respaldo)) as copia:
            origen.backup(copia)
            integridad = copia.execute("PRAGMA integrity_check").fetchone()
            if integridad != ("ok",):
                raise RuntimeError("El respaldo de SQLite no pasó la comprobación de integridad.")
            with closing(sqlite3.connect(restaurada)) as destino:
                copia.backup(destino)

    with closing(sqlite3.connect(restaurada)) as conexion:
        pedido = conexion.execute(
            "SELECT id, estado, fecha_entrega FROM pedidos"
        ).fetchone()
    if pedido != (identificador, "entregado", "2026-12-05"):
        raise RuntimeError("La restauración cambió el identificador, el estado o la fecha.")

    cliente = crear_app({"TESTING": True, "BASE_DATOS": restaurada}).test_client()
    cliente.get("/login")
    with cliente.session_transaction() as sesion:
        token = sesion["csrf"]
    acceso = cliente.post("/login", data={
        "usuario": "operador_demo", "clave": clave, "csrf": token,
    })
    respuesta = cliente.get("/reportes/ganancias.csv")
    if acceso.status_code != 303 or respuesta.status_code != 200:
        raise RuntimeError("Falló el acceso o la descarga tras la restauración.")
    filas = list(csv.reader(StringIO(respuesta.data.decode("utf-8-sig")), delimiter=";"))
    if filas[-1] != ["TOTAL", "2", "0", "7000", "4000", "3000"]:
        raise RuntimeError("El CSV restaurado no coincide con las cifras de control.")
    print("SQLite integrity_check: ok")
    print("Restauración: ID, estado y fecha conservados.")
    print("CSV restaurado: ventas 7000 COP, costos 4000 COP, ganancia bruta 3000 COP.")


if __name__ == "__main__":
    with TemporaryDirectory() as temporal:
        verificar(Path(temporal))
