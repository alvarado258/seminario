# Plan de operación

| Tarea | Responsable | Frecuencia o evento | Comprobación |
|---|---|---|---|
| Respaldar SQLite | Operador autorizado | Antes de actualizar y al cierre de cada día de uso | Identificar fecha y tamaño de la copia. Mantenerla fuera del repositorio y con acceso restringido. |
| Recuperar datos | Mantenedor y operador | Después de una pérdida y en cada simulacro | Restaurar en una ruta separada, comprobar integridad, ingresar y comparar ID, estado y fechas antes de sustituir la base activa. |
| Verificar cambios | Mantenedor | En cada actualización | Ruff, pytest y comprobación de respaldo. Revisar el resultado del workflow antes de aprobar una versión. |
| Atender incidentes | Operador avisa al mantenedor | Error de inicio, fallo de acceso o reporte inconsistente | Anotar hora, operación y síntoma sin credenciales ni datos personales. Resguardar la base actual y trabajar sobre una copia. |

## Respaldo y reversión

Con Flask detenido, copiar `instance/pedidos.sqlite3` a una ubicación restringida fuera del repositorio. Conservar también la copia anterior. En una base de prueba, comprobar `PRAGMA integrity_check` antes de usar el respaldo. Para revertir una actualización, detener Flask, conservar una copia de la base actual, volver a la versión de código aprobada y restaurar su copia compatible si es necesario. Abrir la aplicación, comprobar un pedido conocido y regenerar el CSV. La clave de sesión cambia cuando reinicia la aplicación, así que el operador vuelve a ingresar.

La verificación automatizada usa el método `backup` de SQLite con una base temporal, carga el respaldo en un archivo distinto y comprueba el acceso y el CSV. Ejecutarla desde la raíz con `python -m scripts.verificar_operacion`. El informe conserva la evidencia local. [Script](../scripts/verificar_operacion.py) · [Resultado](evidencias/verificacion-local.txt)

## Uso de IA y límites de esta versión

Codex ayudó a proponer el protocolo de respaldo, los controles de aceptación y la configuración del workflow. Se exigió comprobar una restauración sobre una ruta separada. Se validaron las cifras desde el costo y precio del pedido ficticio. El pipeline ejecuta controles y deja el despliegue local a cargo del operador. El acceso de red, el respaldo programado y la validación con una tienda quedan fuera de la demostración.
