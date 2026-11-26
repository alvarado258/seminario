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

## Funcionalidad de la semana 5

**HU-02 · Registrar un pedido · Prioridad Must.** Como responsable de la
tienda, quiero registrar un pedido para saber qué debo preparar y para cuándo.

- **Aceptación normal.** Dado que inicié sesión y tengo un encargo de 6
  cuadernos para el 28/11/2026, cuando registro las 6 unidades con costo unitario
  de $2.000 y precio unitario de $3.500, entonces el pedido aparece como
  **Pendiente** y muestra esa fecha de entrega.
- **Aceptación de error.** Dado que el formulario tiene artículo, fecha y precios
  válidos, cuando intento guardar 0 unidades, entonces el sistema rechaza
  la cantidad y el pedido no aparece en el listado.

### Contrato del registro

```python
def registrar_pedido(
    conexion: sqlite3.Connection, datos: Mapping[str, str]
) -> int:
```

- **Entrada.** Una conexión SQLite con el esquema inicializado por
  `crear_app` y un mapeo con los campos de formulario `articulo`, `cantidad`,
  `fecha_entrega`, `costo_unitario` y `precio_unitario`, todos como texto.
- **Reglas.** Se quitan espacios al inicio y al final de cada campo. El artículo
  admite de 1 a 120 caracteres. La cantidad es un entero entre 1 y
  2.147.483.647. Los dos importes son pesos enteros entre 0 y 2.147.483.647.
  El formulario envía la fecha como `AAAA-MM-DD` y se guarda en ese formato.
  Los campos adicionales no cambian el estado inicial.
- **Salida.** Inserta exactamente un pedido con estado `pendiente` y devuelve
  su ID entero. Quien llama decide si confirma la transacción. El formulario
  confirma y vuelve al listado con HTTP 303.
- **Error.** Un campo obligatorio ausente o inválido produce `ValueError` y
  no inserta registros. El formulario devuelve HTTP 400 con un mensaje.
- **Supuesto.** La ruta verifica la sesión y el formulario antes de invocar
  esta función. La función usa la conexión que recibe y no la cierra.

Los ejemplos son independientes. Un ID de `1` supone una tabla recién creada.

| Artículo | Cantidad | Fecha | Costo unitario | Precio unitario | Resultado |
|---|---:|---|---:|---:|---|
| Cuadernos | 6 | 2026-11-28 | 2000 | 3500 | Devuelve `1` y registra 6 unidades pendientes. |
| Muestra | 1 | 2026-11-29 | 0 | 0 | Devuelve `1` y conserva ambos importes en cero. |
| Cuadernos | 0 | 2026-11-28 | 2000 | 3500 | Lanza `ValueError` y la tabla permanece vacía. |

### Verificar la funcionalidad

Desde la raíz con las dependencias instaladas, ejecuta `python -m pytest -q`.
En PowerShell también puedes usar `.\.venv\Scripts\python.exe -m pytest -q`.
Las pruebas usan archivos SQLite temporales y no requieren arrancar el servidor.

Para revisar la secuencia de trabajo, ejecuta `git log --oneline`.
