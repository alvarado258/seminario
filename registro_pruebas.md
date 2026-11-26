# Registro de pruebas unitarias

**Proyecto** · Pedidos por encargo
**Estudiante** · Juan David Alvarado Cuéllar
**Fecha** · 2026-11-26
**Base** · `c708b16`, entrega de Semana 6

## 1. Tabla de casos

Los esperados se fijaron con las historias y el contrato de Semana 5 antes de generar las pruebas. Las cantidades y los importes se expresan como enteros. El código devuelve importes en pesos colombianos.

### Regla 1 · Validar los datos del pedido

**Oráculo.** HU-02 exige registrar un pedido válido y rechazar una cantidad de cero sin persistirlo. El contrato de registro fija un artículo de 1 a 120 caracteres, cantidad entera de 1 a 2.147.483.647 y una fecha de calendario válida. Se devuelve el artículo, la cantidad como entero y la fecha ISO. Un dato inválido produce `ValueError`.

**Entrada base.** «Cuaderno Peñón», cantidad `"6"`, fecha `"2026-11-28"`. En las siguientes filas solo cambia el campo indicado.

| ID | Técnica | Partición o límite y entrada | Esperado |
|---|---|---|---|
| D01 | Equivalencia válida | Datos base | `("Cuaderno Peñón", 6, "2026-11-28")` |
| D02 | Límite inferior inválido | Artículo vacío (0 caracteres) | `ValueError` por descripción |
| D03 | Límite inferior válido | Artículo `Ñ` (1) | `("Ñ", 6, "2026-11-28")` |
| D04 | Límite superior válido | Artículo `Ñ` repetido 120 veces | Mismo artículo de 120 caracteres, 6 y fecha base |
| D05 | Límite superior inválido | Artículo de 121 caracteres | `ValueError` por descripción |
| D06 | Equivalencia inválida | Cantidad `"-1"` | `ValueError` por cantidad |
| D07 | Límite inferior inválido | Cantidad `"0"` | `ValueError` por cantidad |
| D08 | Límite inferior válido | Cantidad `"1"` | Artículo base, 1 y fecha base |
| D09 | Límite superior válido | Cantidad `"2147483647"` | Artículo base, 2147483647 y fecha base |
| D10 | Límite superior inválido | Cantidad `"2147483648"` | `ValueError` por cantidad |
| D11 | Equivalencia inválida | Cantidad `"1.5"` | `ValueError` por cantidad |
| D12 | Equivalencia inválida | Cantidad vacía | `ValueError` por cantidad |
| D13 | Límite de calendario válido | Fecha `"2028-02-29"`, año bisiesto | Artículo y cantidad base, fecha `"2028-02-29"` |
| D14 | Límite de calendario válido | Fecha `"2027-02-28"`, año común | Artículo y cantidad base, fecha `"2027-02-28"` |
| D15 | Límite de calendario inválido | Fecha `"2027-02-29"`, año común | `ValueError` por fecha |
| D16 | Equivalencia inválida | Fecha vacía | `ValueError` por fecha |

**Trazabilidad.** Los IDs aparecen en `test_datos_del_pedido` y `test_datos_del_pedido_invalidos`. Se prueba la función con los campos presentes. La normalización de espacios y los campos ausentes se comprueban en las pruebas de `registrar_pedido` de Semana 5.

**Ambigüedad.** HU-02 no fija una restricción de fecha futura ni otros formatos. Se verifica el formato que envía el formulario y la validez del calendario. Los límites numéricos provienen del contrato documentado, con validación del cliente pendiente para requisitos adicionales.

### Regla 2 · Validar costo y precio por unidad

**Oráculo.** Contrato HU-02 y modelo de Semana 4. Los importes del registro se indican en pesos enteros entre 0 y 2.147.483.647 por campo. Se devuelve `(costo, precio)` como enteros. Si uno de los campos es inválido, se lanza `ValueError`.

**Entrada base.** Costo `"2000"` y precio `"3500"`. Cada fila cambia un solo campo.

| ID | Técnica | Partición o límite y entrada | Esperado |
|---|---|---|---|
| P01 | Equivalencia válida | Valores base | `(2000, 3500)` |
| P02 | Límite inferior inválido | Costo `"-1"` | `ValueError` de rango |
| P03 | Límite inferior válido | Costo `"0"` | `(0, 3500)` |
| P04 | Límite superior válido | Costo `"2147483647"` | `(2147483647, 3500)` |
| P05 | Límite superior inválido | Costo `"2147483648"` | `ValueError` de rango |
| P06 | Límite inferior inválido | Precio `"-1"` | `ValueError` de rango |
| P07 | Límite inferior válido | Precio `"0"` | `(2000, 0)` |
| P08 | Límite superior válido | Precio `"2147483647"` | `(2000, 2147483647)` |
| P09 | Límite superior inválido | Precio `"2147483648"` | `ValueError` de rango |
| P10 | Equivalencia inválida | Costo `"0.5"` | `ValueError` de formato |
| P11 | Equivalencia inválida | Precio `"0.5"` | `ValueError` de formato |
| P12 | Equivalencia inválida | Costo vacío | `ValueError` de formato |
| P13 | Equivalencia inválida | Precio vacío | `ValueError` de formato |

**Trazabilidad.** `test_precios_validos` y `test_precios_invalidos`, por ID.

**Ambigüedad.** Un importe de cero es válido en el contrato. Los campos de versiones antiguas pueden estar ausentes en la base, pero un formulario nuevo tiene que aportar los dos importes. La regla no impone que el precio sea mayor que el costo.

### Regla 3 · Resumir ganancias y unidades

**Oráculo.** HU-07 calcula ventas y costo multiplicando cada importe unitario por las unidades entregadas. La ganancia bruta es ventas menos costo. Una entrega con algún importe ausente suma unidades entregadas y sin precios, dejando sus importes fuera del total. HU-08 agrupa cada artículo con nombre equivalente, sin distinguir mayúsculas ni espacios repetidos, y contabiliza por separado pendientes y entregados.

**Tabla de decisión.** Cada fila representa 2 unidades de «Cuaderno Peñón». Las columnas de importes y contadores describen el resultado esperado. En pendientes, los importes no afectan la salida.

| ID | Estado | Costo unitario | Precio unitario | Pend. | Entr. | Reportadas | Sin precios | Ventas | Costo | Ganancia |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R01 | Pendiente | — | — | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| R02 | Entregado | 2000 | 3500 | 0 | 2 | 2 | 0 | 7000 | 4000 | 3000 |
| R03 | Entregado | Ausente | 3500 | 0 | 2 | 0 | 2 | 0 | 0 | 0 |
| R04 | Entregado | 2000 | Ausente | 0 | 2 | 0 | 2 | 0 | 0 | 0 |
| R05 | Entregado | Ausente | Ausente | 0 | 2 | 0 | 2 | 0 | 0 | 0 |

**Particiones y límites adicionales.**

| ID | Técnica | Entrada | Esperado |
|---|---|---|---|
| R00 | Límite inferior | Cero pedidos | Lista vacía |
| R06 | Límite e importes en cero | 1 pedido entregado de 1 unidad, costo y precio 0 | Una fila con 1 unidad reportada, 0 sin precios y los tres importes en cero |
| R07 | Equivalencia válida, pérdida | 2 unidades entregadas, costo 3500 y precio 2000 | Ventas 4000, costo 7000 y ganancia -3000 |
| R08 | Equivalencia, mismo artículo | Una variante con mayúsculas o espacios de «Cuaderno Peñón» tiene 1 unidad pendiente y otra tiene 2 entregadas | Una fila de «Cuaderno Peñón» con 1 pendiente, 2 entregadas y ganancia 3000 |
| R09 | Equivalencia, artículos distintos | 2 «Cuaderno Peñón» pendientes y 1 «Agenda d'Ñapa» entregada con costo 1200 y precio 2000 | Agenda primero, con ganancia 800. Cuaderno tiene 2 pendientes e importes en cero |
| R10 | Partición inválida del contrato interno | Una fila sin la clave `articulo` | `KeyError("articulo")` |

**Trazabilidad.** R01–R07 se ejercitan en `test_decisiones_del_resumen` (R06 y R07 allí son casos adicionales). R00, R08 y R09 están en `test_agrupacion_del_resumen`. R10 está en `test_fila_sin_articulo_lanza_key_error`.

**Ambigüedad.** Los reportes trabajan sobre pedidos validados. Valores ajenos al dominio de SQLite, como un estado diferente de pendiente o entregado, quedan fuera del contrato de esta función. Se comprueba una fila incompleta para mostrar el error de integración. Cero es un importe registrado y se distingue de un importe ausente.

## 2. Revisión de las pruebas propuestas con IA

**Consigna aplicada.** Generar pytest a partir de la regla y de la tabla ya revisada, con un comentario por fila, esperados fijos, tipo exacto de excepción y sin editar producción. Ver [la bitácora de Semana 7](bitacora_ia.md#semana-7--diseño-y-verificación-de-pruebas). No se usó `pytest.approx` porque las tres funciones trabajan con enteros o texto. Las fracciones se prueban como entradas inválidas.

Se aplicaron tres preguntas a cada caso: qué regla respalda el esperado, qué error detectaría y qué entrada distinta cubre. Los IDs enlazan cada fila aprobada con la prueba ejecutable.

| Casos propuestos | Decisión | Origen del esperado y comprobación | Aporte de cada caso o sustitución |
|---|---|---|---|
| D01 | Conservada | HU-02 fija el pedido válido. Se compara la tupla completa. | Verifica el contrato unitario; la prueba de Semana 5 lo verifica con persistencia. |
| D02, D03, D04, D05 | Conservadas | El contrato admite entre 1 y 120 caracteres. Se comprueba el texto exacto o la excepción de descripción. | Los cuatro casos aíslan 0, 1, 120 y 121 caracteres. |
| D06, D07, D08, D09, D10 | Conservadas | El rango de cantidad es 1 a 2147483647. La aserción distingue enteros válidos y rechazos. | Detectan negativos (D06), cero (D07), exclusión del mínimo (D08), exclusión del máximo (D09) y desbordamiento (D10). |
| D11, D12 | Corregidas | La regla pide un entero. Se cambió la comprobación genérica de error por `ValueError` exacto con mensaje de cantidad. | Separa número fraccionario de dato vacío. |
| D13, D14, D15, D16 | Conservadas | Se usó el calendario para fijar el esperado. Una fecha válida debe salir con su valor ISO. | D13 y D14 verifican ambos tipos de año, D15 detecta un día inexistente y D16 detecta ausencia. |
| P01 | Conservada | Los importes válidos se devuelven como dos enteros en orden costo-precio. | Los importes son distintos para detectar un intercambio. |
| P02–P09 | Corregidas | Se separaron los dos campos y se fijaron los valores del contrato. | P02–P05 prueban -1, 0, máximo y máximo+1 para costo; P06–P09 prueban los mismos límites para precio. Cambia un campo por fila. |
| P10–P13 | Conservadas | La regla exige pesos enteros en ambos campos. Se exige `ValueError` de formato. | P10 y P11 rechazan fracciones en costo y precio; P12 y P13 distinguen cuál campo está vacío. |
| R00, R01, R02 | Conservadas | HU-07 y HU-08. Se compara la salida completa. En R02, 2 × 3500 − 2 × 2000 = 3000. | R00 verifica lista vacía; R01 verifica exclusión de pendientes; R02 verifica el cálculo positivo. |
| R03, R04, R05, R06 | Corregidas | La tabla de decisión distingue cada importe ausente y el cero válido. Se comprueban tanto los importes como los contadores. | R03 aísla falta de costo, R04 falta de precio, R05 falta de ambos y R06 conserva los dos ceros registrados. |
| R07, R08, R09, R10 | Conservadas | HU-07 respalda la pérdida, HU-08 la agrupación y el contrato interno el `KeyError`. | R07 conserva el signo; R08 reúne variantes; R09 separa artículos y sus totales; R10 identifica la clave ausente. |
| Propuesta de pendiente sin importes adicional a R01 | Descartada | La tabla indica que los importes son indiferentes cuando está pendiente. | R01 usa importes presentes y comprueba que se ignoran por completo. |
| Propuesta de aproximar `3000` en R02 | Descartada | Los importes son enteros. Se necesitan resultados exactos. | R02 compara los tres importes y todos los contadores. |

Las correcciones anteriores se aplicaron al diseño de las pruebas antes de ejecutarlas. Las 40 nuevas pruebas pasaron en su primera ejecución. No se cambiaron los esperados para acomodar el código.

## 3. Romper el código a propósito

Cada cambio se ejecutó por separado en una copia Git de trabajo, con `python -m pytest -q tests/test_reglas_semana7.py`. Las líneas corresponden a la base sin cambios. Se usó `git restore` después de cada ejecución.

| ID | Cambio temporal | Archivo y línea | Pruebas nuevas que fallaron | Resultado |
|---|---|---|---|---|
| M01 | Admitir 0 como cantidad mínima | `app.py:249` | `test_datos_del_pedido_invalidos[D07]` | 1 fallida. Detectó que se aceptaba una cantidad inválida. |
| M02 | Excluir el máximo de costo usando `<` | `app.py:234` | `test_precios_validos[P04]` | 1 fallida. Detectó el rechazo de un importe válido. |
| M03 | Exigir que falten ambos precios para excluir la entrega | `informes.py:40` | `test_decisiones_del_resumen[R03]`, `test_decisiones_del_resumen[R04]` | 2 fallidas. Detectaron el fallo de cálculo al faltar un solo importe. |
| M04 | Sumar el costo a las ventas al calcular la ganancia | `informes.py:47` | R02, R07 en `test_decisiones_del_resumen`; R08, R09 en `test_agrupacion_del_resumen` | 4 fallidas. Detectaron importes incorrectos en ventas con ganancia o pérdida y en el agrupamiento. |

**Resultado final.** Las pruebas detectaron los cuatro cambios. Ya existía un caso para cada cambio, por lo que no fue necesario añadir otro. Al restaurar el código, la suite quedó en 63 pruebas aprobadas. El código de aplicación coincide con la base de Semana 6.

## 4. Datos de prueba

**Origen.** Se generaron con Codex para una papelería ficticia de Neiva. Se guardan en los fixtures `pedido_sintetico` y `fila_sintetica` y se copian para cada prueba. Las cifras y fechas son valores elegidos para el ejercicio.

**Casos difíciles.** Se incluyeron «Cuaderno Peñón», «Agenda d'Ñapa», variantes en mayúsculas y con espacios repetidos, artículo vacío, tildes, ñ, apóstrofo, fechas inválidas y de año bisiesto, cantidades fuera de rango, importes cero y ausentes, y una ganancia negativa. Estas pruebas usan artículos y pedidos. No contienen datos de clientes, teléfonos ni personas reales.
