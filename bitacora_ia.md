# Bitácora de uso de IA

**Proyecto** · Pedidos por encargo
**Funcionalidad** · HU-02 Registrar un pedido
**Asistente** · Codex en modo agente de código

## Entradas

### 1. Definir casos antes de implementar

- **Fecha** · 2026-11-26
- **Sugerencia** · Probar cantidades en los extremos, importes de cero, datos incompletos y el resultado que ve la persona tras registrar el pedido.
- **Decisión** · Aceptada.
- **Razón** · El contrato tiene límites distintos para la cantidad y los importes. Las pruebas deben distinguirlos y cubrir también los dos criterios de aceptación.
- **Verificación** · En el primer commit se ejecutaron las pruebas. Las ocho directas fallaron porque aún no existía `registrar_pedido`. Pasaron las cinco de la base y la prueba del formulario existente.
- **Commit relacionado** · `7b8c2bd`

### 2. Reutilizar las validaciones existentes

- **Fecha** · 2026-11-26
- **Sugerencia** · Extraer el registro a una función con tipos que reciba la conexión y reutilice las validaciones de fecha, cantidad e importes.
- **Decisión** · Aceptada.
- **Razón** · Crear un pedido desde el formulario y desde una prueba debe aplicar las mismas reglas. El ADR mantiene Flask y SQLite en el mismo proceso.
- **Verificación** · El formulario autenticado respondió con una redirección 303 y mostró el pedido pendiente en el listado. Las 14 pruebas pasaron.
- **Commit relacionado** · `12a1702`

### 3. Normalizar los campos del registro

- **Fecha** · 2026-11-26
- **Sugerencia** · Tomar los campos esperados del mapeo y enviar los valores a las funciones de validación. El primer borrador dejaba el recorte de espacios al formulario.
- **Decisión** · Aceptada con cambios.
- **Razón** · La función definida en el contrato recibe los datos directamente. Debe aceptar una fecha válida con espacios alrededor aunque no la invoque un formulario.
- **Verificación** · `test_recorta_espacios_en_los_campos` falló en el borrador. Después de agregar `.strip()` antes de validar, las 14 pruebas pasaron sin cambios en sus archivos.
- **Commit relacionado** · `12a1702`

### 4. Mantener la transacción en quien llama

- **Fecha** · 2026-11-26
- **Sugerencia considerada** · Confirmar la transacción con `commit()` dentro de `registrar_pedido`.
- **Decisión** · Rechazada.
- **Razón** · El contrato le deja la transacción a quien llama. La ruta Flask ya administra ese límite con el contexto de conexión.
- **Verificación** · Una ejecución aislada insertó un pedido, llamó a `rollback()` y confirmó que la fila no quedó guardada.
- **Commit relacionado** · `12a1702`

### 5. Mantener el estado inicial de SQLite

- **Fecha** · 2026-11-26
- **Sugerencia considerada** · Incluir el estado recibido del formulario en el `INSERT`.
- **Decisión** · Rechazada.
- **Razón** · HU-02 exige iniciar en Pendiente. Marcar como entregado corresponde a otra operación.
- **Verificación** · Una comprobación con datos ficticios agregó el campo `estado=entregado` a la entrada. SQLite guardó el pedido como `pendiente`.
- **Commit relacionado** · `12a1702`

### 6. Compartir la lista de campos

- **Fecha** · 2026-11-26
- **Sugerencia** · Reutilizar una constante con los campos aceptados por el registro y el formulario. Identificar el retorno como `id_insertado`.
- **Decisión** · Aceptada.
- **Razón** · La lista estaba declarada dos veces. Una sola definición evita que los campos del formulario y los de la función se desalineen.
- **Verificación** · Volví a ejecutar la suite completa y pasaron 14 pruebas. La comparación con el commit rojo confirma que ningún archivo de pruebas cambió.
- **Commit relacionado** · `cdc63ad`

## Resumen

| Decisión | Cantidad |
|---|---:|
| Aceptadas | 3 |
| Aceptadas con cambios | 1 |
| Rechazadas | 2 |

## Errores que atraparon las pruebas

El primer borrador enviaba una fecha con espacios directamente a la validación.
`test_recorta_espacios_en_los_campos` obtuvo un `ValueError` cuando esperaba un
pedido válido. La solución fue recortar los espacios de los cinco campos antes
de validar. Ese cambio hizo pasar la prueba sin editarla.

## Reflexión final

- El asistente ayudó a convertir una historia en un contrato con entradas y resultados exactos.
- Las pruebas hicieron visible que registrar un pedido incluye guardar el estado inicial.
- El caso de la fecha con espacios detectó un error que el formulario por sí solo ocultaba.
- Reutilizar las validaciones evitó duplicar las reglas del proyecto.
- La prueba del formulario confirmó que la función se integra con el flujo que usa la tienda.
- Para la siguiente funcionalidad, definiría desde el contrato quién administra la transacción y qué valores se normalizan.

## Semana 6 · Revisión de código y seguridad

### 1. Segunda revisión de la base

- **Fecha** · 2026-11-26.
- **Asistente y prompt** · Agente revisor de Codex. Revisa defensivamente y en solo lectura la base de Semana 5. Para consultas parametrizadas, secretos, hash, acceso, dependencias y legibilidad, devuelve archivo y línea, severidad, evidencia, clasificación como confirmado o sospecha, y corrección defensiva.
- **Decisión** · Aceptada con cambios.
- **Razón** · Se confirmaron los controles faltantes de sesión y host. Se descartó la sospecha de inyección porque la columna viene de literales internos. Se descartó la sospecha de claves en claro al revisar la generación de la clave de sesión y el hash de usuarios.
- **Verificación** · Se contrastó con app.py, auth.py, el historial de Git y la salida de Ruff y pip-audit. Las comprobaciones quedaron en revision_seguridad.md.
- **Commits** · `3ec9676`, `5f60801`, `5b16ce0`, `b58d9cb` y `b999403`.

### 2. Corregir la validación de cuenta

- **Fecha** · 2026-11-26.
- **Sugerencia** · Comprobar en SQLite que el usuario de la sesión todavía existe.
- **Decisión** · Aceptada con cambios.
- **Razón** · El número de cuenta puede reutilizarse en SQLite. Se vinculó la sesión a la cuenta vigente mediante una marca derivada del hash de la cuenta y firmada con la clave de la aplicación.
- **Verificación** · La prueba recreó una cuenta de prueba con el mismo ID y verificó que la sesión anterior queda invalidada al solicitar un reporte.
- **Commit** · `5f60801`.

### 3. Evitar contraseñas en argumentos

- **Fecha** · 2026-11-26.
- **Sugerencia considerada** · Mantener el argumento de contraseña para facilitar la automatización de altas.
- **Decisión** · Rechazada.
- **Razón** · Las contraseñas introducidas como argumentos pueden quedar en el historial de la terminal. La revisión manual detectó este detalle después de recibir la segunda revisión.
- **Verificación** · La prueba usa el comando con entrada oculta, confirma que el valor ficticio no se imprime y comprueba que SQLite almacena scrypt.
- **Commit** · `5b16ce0`.

### 4. Refactorizar bajo control del agente

- **Fecha** · 2026-11-26.
- **Instrucción delimitada** · En `semana6/revision-seguridad`, extraer la escritura de edición para separar HTTP y SQLite, mantener el contrato de registrar pedidos y resolver Ruff con E, F, B y S. Conservar intactas las pruebas de Semana 5.
- **Decisión** · Aceptada.
- **Razón** · La ruta queda a cargo del formulario y la respuesta. La función de actualización se ocupa de validar y persistir.
- **Verificación** · Se revisó el diff de la rama respecto a `19f9aa8`. Se comprobaron los filtros de estado y los parámetros SQL y se ejecutaron Ruff y las 23 pruebas antes de integrar. El diff de las cuatro pruebas anteriores está vacío.
- **Commit** · `b999403`.

## Semana 7 · Diseño y verificación de pruebas

### 1. Diseñar los casos antes del código de pruebas

- **Fecha** · 2026-11-26.
- **Herramienta y consigna** · Codex. A partir de HU-02, HU-07, HU-08 y del contrato, separa entradas válidas de inválidas, marca los valores contiguos de cada borde y construye una tabla de decisión para las entregas.
- **Decisión** · Aceptada con cambios. Se distinguió un importe ausente de un importe cero, y se descartó exigir que la venta superara al costo.
- **Verificación** · Se revisaron los resultados contra las reglas escritas antes de consultar la ejecución del código. Las tablas quedaron en `71aa73a`.

### 2. Generar y revisar pytest

- **Fecha** · 2026-11-26.
- **Consigna** · Codex. Convierte la tabla en pruebas pytest parametrizadas. Conserva los IDs, comenta cada fila, exige el tipo exacto de error y fija los esperados desde el oráculo. Deja el código de aplicación intacto.
- **Decisión** · Aceptada con cambios. Se separaron los bordes por campo, se exigieron resultados completos y se descartó el pendiente sin importes por redundante.
- **Verificación** · Se revisó cada caso con las tres preguntas del registro. Las 40 pruebas nuevas pasaron y Ruff no reportó avisos. El código de pruebas quedó en `6c5d3e7`.

### 3. Generar datos sintéticos

- **Fecha** · 2026-11-26.
- **Consigna** · Codex. Propón datos para pedidos ficticios de papelería en Neiva, con ñ, apóstrofo, mayúsculas, espacios, texto vacío e importes cero o ausentes.
- **Decisión** · Aceptada. Se conservaron nombres de artículos ficticios. Los datos personales quedaron fuera del diseño.
- **Verificación** · Se comprobó que los fixtures alimentan las tres funciones y permiten diferenciar texto vacío, ceros y ausencias. R08 y R09 verifican nombres y totales exactos.

### 4. Comprobar que las pruebas detectan errores

- **Fecha** · 2026-11-26.
- **Consigna** · Codex. Cambia de forma aislada un mínimo de cantidad, un máximo de precio, la decisión de importes ausentes y la operación de ganancia. Ejecuta las pruebas y restaura el archivo después de cada ejecución.
- **Decisión** · Aceptada. Se probaron cuatro fallos controlados en reglas de negocio.
- **Verificación** · Los cuatro cambios produjeron fallos en los IDs registrados. Se verificó el diff tras `git restore` y se repitió la suite completa.

## Cierre integrador · Fundamentos, requisitos y diseño

- **Fundamentos.** ChatGPT ayudó a delimitar el alcance. La indicación «necesito algo que sea rapido» se concretó en un CRUD de pedidos para un equipo. Se revisaron las operaciones del formulario y el filtro existente. [Propuesta](docs/01-propuesta.md) · [Prompts 01 a 04](docs/02-bitacora-requisitos.md).
- **Requisitos.** ChatGPT convirtió las solicitudes del proyecto en historias y criterios. Se ajustó la persistencia a una comprobación de reinicio y se registró como pendiente la entrevista con un cliente. [Matriz y guion](docs/02-requisitos.md) · [Bitácora de requisitos](docs/02-bitacora-requisitos.md).
- **Diseño.** ChatGPT comparó tres alternativas y propuso vistas C4. Se verificó el cálculo de pesos y se corrigió la ubicación de SQLite y la responsabilidad de los CSV mediante el código y ADR-001. [Prompts y diseño](docs/03-diseno.md) · [ADR-001](docs/03-adr-001.md).

## Cierre integrador · Operación y sustentación

### 1. Convertir el respaldo en una prueba de recuperación

- **Consigna de trabajo a Codex.** Preparar la evidencia de operación solicitada por la entrega final. Comprobar que SQLite, pytest y el CSV puedan verificarse con datos ficticios.
- **Decisión.** Se incorporó el workflow de lint, pruebas y recuperación. Se amplió la propuesta de respaldo con una restauración separada y una comprobación de integridad y del resultado visible.
- **Verificación.** En ejecución local, Ruff aprobó, pytest informó 63 pruebas y el CSV de la base restaurada conservó la ganancia bruta de 3.000 COP. La corrida de GitHub se verificará después de publicar los commits.
- **Evidencia.** [Workflow y comprobación](https://github.com/alvarado258/seminario/commit/f3442df) · [Salida local](docs/evidencias/verificacion-local.txt).

### 2. Comprobar la mutación antes de citarla

- **Consigna de trabajo a Codex.** Reproducir M04 en una copia aislada y conservar la salida de pytest. Restaurar el archivo y repetir las pruebas.
- **Decisión y verificación.** El cambio de resta a suma produjo cuatro fallos. La primera reejecución tras restituir el archivo conservó bytecode de la copia. Se comprobó la resta en el archivo, se limpió el bytecode temporal y se repitió el comando. Pasaron las 40 pruebas de reglas. El cambio temporal quedó fuera del historial.
- **Evidencia.** [Resultados M04](docs/evidencias/mutacion-m04.txt) · [Registro original](registro_pruebas.md).

### 3. Organizar el informe y preparar la defensa

- **Solicitud.** Integrar los módulos 1 a 6, responder cómo se usó y verificó la IA, preparar un informe según la plantilla y presentar evidencias en un máximo de ocho diapositivas.
- **Decisión.** Se usó Codex para organizar el borrador, elaborar las diapositivas y preparar preguntas de práctica. Las afirmaciones se cotejaron con los documentos y el historial. Se mantuvieron explícitas la falta de entrevista y la necesidad de verificar la corrida remota.
- **Verificación.** Se contrastaron los cuatro casos del informe con las bitácoras y los commits. Se usaron salidas de ejecución sin datos de clientes. La autoría puede identificarse en el envío del aula virtual.
- **Evidencia.** [Informe integrador](informe_final.md) · [Guion de ensayo](docs/guion-sustentacion.md).

### 4. Mejorar la consulta con tarjetas interactivas

- **Fecha y herramienta.** 27 de noviembre de 2026. Codex.
- **Solicitud.** Mejorar la visualización y permitir filtrar al pulsar Pendientes, Vencidos, Para hoy o Entregados.
- **Decisión.** Se integraron los filtros en Flask y se enlazaron desde la plantilla. La persona responsable aplicó los cambios en VS Code y publicó el incremento.
- **Verificación.** La prueba manual registró HTTP 200 para los cuatro filtros y el regreso al listado general. En la copia integrada pasaron Ruff, las 63 pruebas y el ejercicio de recuperación. HTTP 200 confirma que las páginas cargaron. El registro de la corrida remota se consulta en Actions.
- **Evidencia.** [Commit del panel](https://github.com/alvarado258/seminario/commit/f5e694704b111627a76693daa07444c4f0902bca) · [Verificación local](docs/evidencias/verificacion-tarjetas.txt).
