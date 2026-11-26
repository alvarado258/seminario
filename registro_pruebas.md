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
| R09 | Equivalencia, artículos distintos | «Cuaderno Peñón» pendiente y «Agenda d'Ñapa» entregada | Dos filas independientes, ordenadas por artículo, con totales separados |
| R10 | Partición inválida del contrato interno | Una fila sin la clave `articulo` | `KeyError("articulo")` |

**Trazabilidad.** R01–R07 se ejercitan en `test_decisiones_del_resumen` (R06 y R07 allí son casos adicionales). R00, R08 y R09 están en `test_agrupacion_del_resumen`. R10 está en `test_fila_sin_articulo_lanza_key_error`.

**Ambigüedad.** Los reportes trabajan sobre pedidos validados. Valores ajenos al dominio de SQLite, como un estado diferente de pendiente o entregado, quedan fuera del contrato de esta función. Se comprueba una fila incompleta para mostrar el error de integración. Cero es un importe registrado y se distingue de un importe ausente.
