# Despliegue local

Usar un solo equipo con Python 3.13. En PowerShell, abrir la carpeta que contiene `app.py` y ejecutar:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-revision.txt
.\.venv\Scripts\python.exe -m flask --app app:crear_app crear-usuario
.\.venv\Scripts\python.exe -m flask --app app:crear_app run --host 127.0.0.1 --port 8000
```

Si el entorno está en la carpeta superior, usar `..\.venv\Scripts\python.exe` desde la carpeta con `app.py`. La cuenta de la demostración debe ser ficticia y su contraseña se escribe en la terminal sin eco. Abrir http://127.0.0.1:8000. Flask se detiene con Ctrl+C.

Comprobación de aceptación. Iniciar sesión, registrar dos cuadernos de prueba con costo unitario de 2.000 COP y precio de 3.500 COP, marcar como entregado y verificar la ganancia bruta de 3.000 COP. Si el puerto está ocupado, usar 8001 en el comando y en el navegador. Mantener el enlace en 127.0.0.1. La aplicación se valida como prototipo local de un equipo.

[Procedimientos operativos](06-operacion.md) · [Workflow](../.github/workflows/ci.yml) · [Ejecuciones en GitHub](https://github.com/alvarado258/seminario/actions)
