import hmac
import secrets
import sqlite3
from contextlib import closing

import click
from flask import abort, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


def configurar_acceso(app, conectar):
    """Registra acceso y gestión de cuentas en Flask usando conectar().

    No devuelve un valor. Propaga errores de SQLite al preparar las cuentas.
    """
    with closing(conectar()) as conexion, conexion:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL UNIQUE COLLATE NOCASE,
                clave_hash TEXT NOT NULL
            )
        """)

    @app.cli.command("crear-usuario")
    @click.option("--usuario", prompt="Usuario")
    def crear_usuario(usuario):
        usuario = usuario.strip()
        if not 1 <= len(usuario) <= 40:
            raise click.ClickException("El usuario debe tener entre 1 y 40 caracteres.")
        clave = click.prompt("Contraseña", hide_input=True, confirmation_prompt=True)
        if not 10 <= len(clave) <= 128:
            raise click.ClickException("Usa una contraseña de 10 a 128 caracteres.")

        clave_hash = generate_password_hash(clave, method="scrypt")
        try:
            with closing(conectar()) as conexion, conexion:
                conexion.execute(
                    "INSERT INTO usuarios (nombre, clave_hash) VALUES (?, ?)",
                    (usuario, clave_hash),
                )
        except sqlite3.IntegrityError:
            raise click.ClickException("Ese usuario ya existe.") from None
        click.echo(f"Usuario creado: {usuario}")

    @app.context_processor
    def datos_sesion():
        return {"token_formulario": token_formulario}

    def token_formulario():
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)
        return session["csrf"]

    def marca_de_cuenta(clave_hash: str) -> str:
        """Devuelve una marca de sesión a partir del hash y la clave de Flask."""
        clave_firma = app.secret_key
        if isinstance(clave_firma, str):
            clave_firma = clave_firma.encode()
        return hmac.new(clave_firma, clave_hash.encode(), "sha256").hexdigest()

    @app.before_request
    def verificar_acceso():
        """Valida cuenta y CSRF antes de procesar la solicitud activa.

        Devuelve None si procede, redirige sin sesión o aborta 400 por CSRF.
        """
        if request.endpoint in (None, "static"):
            return None

        usuario_id = session.get("usuario_id")
        if usuario_id is not None:
            with closing(conectar()) as conexion:
                cuenta = conexion.execute(
                    "SELECT clave_hash FROM usuarios WHERE id = ?",
                    (usuario_id,),
                ).fetchone()
            if cuenta is None or not secrets.compare_digest(
                session.get("marca_usuario", ""),
                marca_de_cuenta(cuenta["clave_hash"]),
            ):
                session.clear()

        if request.endpoint != "login" and "usuario_id" not in session:
            return redirect(url_for("login"), code=303)

        if request.method == "POST":
            esperado = session.get("csrf")
            recibido = request.form.get("csrf", "").encode()
            if esperado is None or not secrets.compare_digest(esperado.encode(), recibido):
                abort(400, "El formulario caducó. Recarga la página y vuelve a intentarlo.")

        return None

    @app.after_request
    def evitar_cache(respuesta):
        if request.endpoint != "static":
            respuesta.headers["Cache-Control"] = "no-store"
        return respuesta

    @app.route("/login", methods=["GET", "POST"])
    def login():
        """Valida el formulario activo y abre una sesión o devuelve HTTP 401."""
        if "usuario_id" in session:
            return redirect(url_for("inicio"), code=303)
        if request.method == "GET":
            return render_template("login.html")

        nombre = request.form.get("usuario", "").strip()
        clave = request.form.get("clave", "")
        with closing(conectar()) as conexion:
            usuario = conexion.execute(
                "SELECT id, clave_hash FROM usuarios WHERE nombre = ?", (nombre,)
            ).fetchone()

        if (
            usuario is None
            or len(clave) > 128
            or not check_password_hash(usuario["clave_hash"], clave)
        ):
            error = "Usuario o contraseña incorrectos."
            return render_template("login.html", error=error, nombre=nombre), 401

        session.clear()
        session["usuario_id"] = usuario["id"]
        session["marca_usuario"] = marca_de_cuenta(usuario["clave_hash"])
        return redirect(url_for("inicio"), code=303)

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"), code=303)
