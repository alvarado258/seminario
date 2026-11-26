# Informe de revisión de código y seguridad

Pedidos por encargo · Juan David Alvarado Cuéllar · 2026-11-26
Base revisada: `19f9aa8` · Rama: `semana6/revision-seguridad`

## 1. Herramientas y criterios

- **Ruff 0.17.6** con E, F, B y S. La ejecución inicial, con el ancho predeterminado de 88, reportó 85 avisos. Con la configuración del proyecto y las correcciones, `ruff check .` queda limpio.
- **pytest 9.2.0.** De 14 pruebas en la base a 23 al cierre. Los cuatro archivos de pruebas originales se conservaron intactos.
- **pip-audit 2.10.1.** No reportó vulnerabilidades conocidas en las dependencias del proyecto en la fecha de revisión. Las cuatro dependencias condicionales se consultaron por separado. Se revisaron corrección, legibilidad y seguridad con Codex y se contrastaron los resultados con el código.

| Punto | Resultado |
|---|---|
| Inyección | Las entradas de usuario se pasan como parámetros SQLite. Las columnas de migración vienen de dos literales internos. |
| Secretos | `.env` está ignorado. Se añadió un `.env.example` sin credenciales. La clave de sesión se genera al iniciar. Se inspeccionaron archivos y patrones de credenciales en todos los commits disponibles. |
| Contraseñas | Werkzeug guarda scrypt con sal. En pruebas, el hash almacenado difiere del texto ingresado. La CLI pide la clave en un prompt oculto. |
| Acceso | Existe un solo rol operativo. Se exige sesión vigente para pedidos y reportes y token CSRF para cambios. Se comprobaron rechazos sin sesión, sin token y tras recrear una cuenta. |
| Dependencias | Versiones fijadas para Flask, pytest y sus dependencias. Se auditaron las versiones activas y los paquetes condicionales. Las herramientas de revisión se instalan aparte. |

## 2. Hallazgos y correcciones

Las líneas corresponden a la base `19f9aa8`.

| ID y ubicación | Problema | Categoría | Severidad | Corrección | Commit |
|---|---|---|---|---|---|
| H-01 · `app.py:18–25` | Host y tamaño del formulario no delimitados | Configuración | Media | Hosts locales y límite de 32 KiB, con pruebas 400 y 413. | `3ec9676` |
| H-02 · `auth.py:50–53` | La sesión solo comprobaba que llevaba un ID | Acceso | Media | Se valida la cuenta vigente y su marca de sesión. | `5f60801` |
| H-03 · `auth.py:22`, `.gitignore:6` | La CLI admitía la clave como argumento y faltaba el ejemplo de entorno | Secretos | Media | Entrada oculta y `.env.example` sin credenciales. | `5b16ce0` |
| H-04 · `requirements.txt:1–2` | Dependencias transitivas sin versión fijada | Reproducibilidad | Baja | Se fijaron las versiones y se verificaron con pip-audit. | `b58d9cb` |
| H-05 · `app.py:82–135, 181` | La ruta mezclaba validación, escrituras y HTTP. Usaba un `assert` en producción. | Legibilidad y robustez | Baja | Se separó la actualización y se añadió una excepción explícita. | `b999403` |

**Excepciones del linter.** S101 se excluye en `tests/*.py` porque pytest usa `assert`. E501 se excluye en `tests/test_acceso_reportes.py` para conservar su SQL de preparación original. El ancho del proyecto es de 100 caracteres.

## 3. Segunda revisión con IA

**Prompt.** Revisar la base de Semana 5 en solo lectura y devolver archivo, línea, severidad y evidencia para consultas, secretos, hash, acceso, dependencias y legibilidad. Separar hallazgos confirmados de sospechas. La bitácora detalla la revisión.

| Hallazgo de IA | Clasificación y verificación |
|---|---|
| Sesión y host | Reales. El guard original verificaba solo la presencia del ID y Flask tenía el host sin restringir. Las regresiones verifican ambos controles. |
| Entorno, versiones y legibilidad | Reales. Se revisaron los archivos seguidos por Git, las versiones resueltas, la ruta de escritura y la salida de Ruff. |
| SQL interpolado e indicios de claves en claro | Falsas alarmas. Se rastreó la columna a literales y se verificaron parámetros SQL, generación de clave de sesión y hash scrypt con sal. |

**Omisión de la segunda revisión.** El argumento `--clave` podía terminar en el historial de la terminal. La revisión local detectó el riesgo y lo corrigió en H-03.

## 4. Pendientes

| Pendiente | Motivo y plan |
|---|---|
| Configuración para red compartida | El alcance es un equipo local. Si se amplía, diseñar TLS, limitación de intentos y gestión de cuentas apropiada para ese despliegue antes de habilitar acceso remoto. |

**Claves expuestas identificadas:** ninguna en el historial inspeccionado. Las credenciales de las pruebas son ficticias.
