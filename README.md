# Pedidos por encargo

Aplicación local en Flask y SQLite con inicio de sesión, gestión de pedidos y reportes descargables.

## Actualizar la versión que ya funciona

1. Detén Flask con **Ctrl+C**.
2. Descomprime el ZIP nuevo. Copia el **contenido** de su carpeta `Pedidos_por_Encargo` sobre la carpeta de tu proyecto actual, donde ya están `app.py` e `instance`. Acepta reemplazar los archivos de código. Conserva la carpeta `instance` porque contiene tus pedidos.
3. En la terminal de VS Code, desde esa carpeta, ejecuta estos comandos. El primero te pide el usuario y la contraseña, de al menos 10 caracteres.

```powershell
& ..\.venv\Scripts\python.exe -m flask --app app:crear_app crear-usuario
& ..\.venv\Scripts\python.exe -m flask --app app:crear_app run --host 127.0.0.1 --port 8000
```

Crea el usuario una sola vez. Para volver a iniciar la aplicación, basta con el segundo comando. Abre [http://127.0.0.1:8000](http://127.0.0.1:8000). Si usabas el puerto 8080, cambia el puerto en el comando y en la dirección del navegador.

## Instalar desde cero

Abre en Visual Studio Code la carpeta con `app.py` y `requirements.txt`. Con Python 3.10 o superior, ejecuta en PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app:crear_app crear-usuario
.\.venv\Scripts\python.exe app.py
```

Abre [http://127.0.0.1:8000](http://127.0.0.1:8000). La aplicación crea `instance/pedidos.sqlite3` al iniciar. Los usuarios y pedidos se guardan en ese archivo. Tras reiniciar el servidor, vuelve a iniciar sesión.

## Pedidos y reportes

- Cada pedido registra el costo y el precio **por unidad**, en pesos colombianos enteros.
- El reporte de ganancias calcula la ganancia bruta como ventas menos costo de los pedidos entregados. Cada importe unitario se multiplica por la cantidad. Los pedidos anteriores con datos faltantes aparecen en el conteo de unidades sin precios y se pueden actualizar desde **Pedidos**.
- El reporte de productos agrupa los artículos por su descripción y suma las unidades pendientes y entregadas. Usa el mismo nombre para pedidos de un mismo producto. Las mayúsculas y los espacios repetidos se unifican.
- Ambos reportes se descargan en CSV para Excel.

## Pruebas

Desde la carpeta que contiene `app.py`:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Si reutilizas el entorno de la carpeta superior, cambia `.\.venv` por `..\.venv`. Las pruebas usan una base temporal.
