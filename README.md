# Pedidos por encargo

## 1. Qué es

Aplicación local para una tienda. Permite iniciar sesión, registrar encargos, cambiar su fecha y estado, eliminar pendientes duplicados y descargar reportes CSV de productos y ganancias brutas.

## 2. Requisitos

Python 3.10 o superior. SQLite viene con Python. Las dependencias y sus versiones están en `requirements.txt`. Git permite consultar el historial de la entrega.

## 3. Instalación

Abre la carpeta donde está `app.py` en VS Code. En un proyecto nuevo, ejecuta en PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -r requirements-revision.txt
```

El último comando instala Ruff y pip-audit para la revisión. En Linux se usa `python3 -m venv .venv` y luego `.venv/bin/python` en lugar de la ruta de PowerShell. Para actualizar una instalación anterior, detén Flask, superpón los archivos de código y conserva `instance/pedidos.sqlite3`.

## 4. Ejecución

Desde la raíz, crea una cuenta la primera vez. El CLI pide la contraseña sin mostrarla y requiere entre 10 y 128 caracteres.

```powershell
.\.venv\Scripts\python.exe -m flask --app app:crear_app crear-usuario
.\.venv\Scripts\python.exe -m flask --app app:crear_app run --host 127.0.0.1 --port 8000
```

Abre [http://127.0.0.1:8000](http://127.0.0.1:8000). La base se crea en `instance/pedidos.sqlite3`. Si usabas el puerto 8080, cámbialo tanto en el comando como en la URL. La aplicación se configuró para un equipo local. `.env.example` documenta las opciones de ejecución de Flask. El arranque anterior incluye los valores explícitamente y no necesita cargar un archivo `.env`.

## 5. Pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\pip-audit.exe -r requirements.txt
```

Las pruebas usan bases temporales. La revisión incluye sesión, cuenta vigente, token de formulario y límites de solicitud.

### Funcionalidad de la semana 5


**HU-02 · Registrar un pedido · Prioridad Must.** Como responsable de la
tienda, quiero registrar un pedido para saber qué debo preparar y para cuándo.

- **Aceptación normal.** Dado que inicié sesión y tengo un encargo de 6
  cuadernos para el 28/11/2026, cuando registro las 6 unidades con costo unitario
  de $2.000 y precio unitario de $3.500, entonces el pedido aparece como
  **Pendiente** y muestra esa fecha de entrega.
- **Aceptación de error.** Dado que el formulario tiene artículo, fecha y precios
  válidos, cuando intento guardar 0 unidades, entonces el sistema rechaza
  la cantidad y el pedido no aparece en el listado.

#### Contrato del registro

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

#### Verificar la funcionalidad

Desde la raíz con las dependencias instaladas, ejecuta `python -m pytest -q`.
En PowerShell también puedes usar `.\.venv\Scripts\python.exe -m pytest -q`.
Las pruebas usan archivos SQLite temporales y no requieren arrancar el servidor.

Para revisar la secuencia de trabajo, ejecuta `git log --oneline`.


## 6. Estructura

| Ruta | Contenido |
|---|---|
| `app.py` | Factoría Flask, esquema SQLite y operaciones de pedidos. |
| `auth.py` | Cuentas, inicio y cierre de sesión y controles de formulario. |
| `informes.py` | Agregación de pedidos y descarga CSV. |
| `templates/`, `static/` | Vistas Jinja2 y estilos. |
| `tests/` | Pruebas del proyecto y regresiones de seguridad. |
| `pyproject.toml` | Reglas de Ruff. |

## 7. Uso de IA

Codex apoyó la segunda revisión, las correcciones y la documentación. [revision_seguridad.md](revision_seguridad.md) registra los hallazgos verificados y sus commits. [bitacora_ia.md](bitacora_ia.md) explica qué sugerencias se aceptaron, ajustaron o descartaron.

## 8. Autor y licencia

Juan David Alvarado Cuéllar. Proyecto académico del Seminario de IA aplicada al ciclo de vida del software. No se ha declarado una licencia de distribución.

## Entrega final del seminario

La aplicación gestiona pedidos y reportes en un equipo, con Flask y SQLite. Para una instalación nueva en Windows, sigue la [guía de despliegue](docs/06-despliegue.md). Para verificar cambios desde la raíz del repositorio:

```powershell
python -m pip install -r requirements.txt -r requirements-revision.txt
python -m ruff check .
python -m pytest -q
python -m scripts.verificar_operacion
```

[Documentos por módulo](docs/README.md) · [Bitácora de IA](bitacora_ia.md) · [Pipeline en GitHub Actions](https://github.com/alvarado258/seminario/actions)
