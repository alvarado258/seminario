import pytest

from app import crear_app


@pytest.fixture
def entorno(tmp_path):
    base_datos = tmp_path / "pruebas.sqlite3"
    app = crear_app({"TESTING": True, "BASE_DATOS": base_datos})
    resultado = app.test_cli_runner().invoke(
        args=["crear-usuario", "--usuario", "pruebas"], input="Clave-de-pruebas\nClave-de-pruebas\n"
    )
    assert resultado.exit_code == 0, resultado.output
    return app, base_datos


def token(cliente):
    with cliente.session_transaction() as sesion:
        return sesion["csrf"]


def iniciar_sesion(cliente, clave="Clave-de-pruebas"):
    cliente.get("/login")
    return cliente.post("/login", data={
        "usuario": "pruebas", "clave": clave, "csrf": token(cliente),
    })


@pytest.fixture
def cliente_autenticado(entorno):
    app, _ = entorno
    cliente = app.test_client()
    assert iniciar_sesion(cliente).status_code == 303
    cliente.get("/")
    return cliente
