# Bitácora de uso de IA

**Proyecto** · Pedidos por encargo
**Estudiante** · Juan David Alvarado Cuéllar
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
