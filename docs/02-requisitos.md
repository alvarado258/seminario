# Documento de requisitos del proyecto final

Pedidos por encargo · Seminario de IA aplicada al ciclo de vida del software · Semana 3

26 de noviembre de 2026

Versión. 1.1 · Validación con cliente pendiente.

## 1. Introducción

Propósito. Ayudar a quien atiende una tienda a registrar encargos, preparar los pendientes y consultar las ganancias por entregas.

Alcance. Aplicación local con inicio y cierre de sesión, registro de pedidos, filtro por estado, edición de pendientes, eliminación de duplicados pendientes y dos reportes CSV. Fuera de esta versión quedan el inventario físico, los pagos en línea y la facturación electrónica.

Cliente previsto. Responsable de una tienda que recibe pedidos por encargo.

Entrevista. Pendiente. Se realizará con un cliente real o un compañero en ese rol. Falta confirmar fecha, duración y permiso para grabar y usar la transcripción con IA.

## 2. Actores

| Actor | Qué hace en el sistema | Tipo |
| --- | --- | --- |
| Responsable de la tienda | Gestiona los encargos, actualiza las entregas y consulta o descarga los reportes. | Persona |

## 3. Necesidades con cita

Citas provisionales del chat del proyecto. Se sustituirán por las citas textuales de la entrevista.

| ID | Necesidad | Cita del chat | Tipo |
| --- | --- | --- | --- |
| N-01 | Gestionar pedidos mediante un CRUD. | «esa propuesta no la podemos hacer tipo crud?» | Funcional |
| N-02 | Conservar los pedidos en una base de datos local. | «eso lleva base de datos ??» | No funcional |
| N-03 | Pedir inicio de sesión para acceder a pedidos y reportes. | «quiero que le metamos mas cositas como un login» | Funcional |
| N-04 | Consultar la ganancia de los pedidos entregados. | «quieo que entregue reportes de ls ganancias y de los productos» | Funcional |
| N-05 | Consultar unidades pendientes y entregadas por artículo. | «quieo que entregue reportes de ls ganancias y de los productos» | Funcional |
| N-06 | Ejecutar el proyecto desde una carpeta abierta en VS Code. | «ahora neceesito que me hagas ese proyecto y me lodes en una carpeta para yo correrlo en visual» | No funcional |

## 4. Historias de usuario y criterios de aceptación

### HU-01 Ingresar al sistema

Como responsable de la tienda, quiero iniciar sesión para acceder a los pedidos y reportes. Origen N-03.

E1 Credenciales válidas. Dado que el usuario de prueba tienda01 está registrado y tiene una contraseña configurada, cuando ingresa tienda01 y su contraseña válida, entonces el sistema abre el listado de pedidos.

E2 Contraseña incorrecta. Escenario de error. Dado que tienda01 está registrado, cuando ingresa la contraseña incorrecta Clave-errada-01, entonces el sistema muestra «Usuario o contraseña incorrectos» y el listado sigue protegido.

### HU-02 Registrar un pedido

Como responsable de la tienda, quiero registrar un pedido para saber qué debo preparar y para cuándo. Origen N-01.

E1 Pedido válido. Dado que he iniciado sesión y tengo un encargo de 6 cuadernos para el 28/11/2026, cuando registro las 6 unidades con costo unitario de $2.000 y precio unitario de $3.500, entonces el pedido aparece como Pendiente con fecha 28/11/2026.

E2 Cantidad de cero. Escenario de error. Dado que el formulario tiene Cuadernos, fecha 28/11/2026 y precios válidos, cuando intento guardar 0 unidades, entonces el sistema rechaza la cantidad y el pedido no aparece en el listado.

### HU-03 Consultar pedidos por estado

Como responsable de la tienda, quiero filtrar los pedidos por estado para saber cuáles debo preparar. Origen N-01.

E1 Filtro de pendientes. Dado que el pedido 1 de Cuadernos está pendiente y el 2 de Lápices está entregado, cuando selecciono Pendientes y pulso Filtrar, entonces se muestra el pedido 1 y se oculta el pedido 2.

E2 Consulta sin sesión. Escenario de error. Dado que el pedido 1 está pendiente y la sesión se cerró, cuando intento abrir la lista con el filtro Pendientes, entonces el sistema me dirige a Iniciar sesión sin mostrar el pedido.

### HU-04 Editar la fecha de entrega

Como responsable de la tienda, quiero corregir la fecha de entrega para atender un cambio del encargo. Origen N-01.

E1 Cambio de fecha. Dado que el pedido pendiente 1 vence el 27/11/2026 y sus precios están completos, cuando edito la fecha al 28/11/2026 y guardo, entonces al volver al listado aparece el 28/11/2026.

E2 Fecha inválida. Escenario de error. Dado que el pedido pendiente 1 tiene fecha 27/11/2026 y precios válidos, cuando intento guardar 31/11/2026, entonces el sistema rechaza la fecha y conserva el 27/11/2026.

## 4. Historias de usuario y criterios de aceptación

### HU-05 Eliminar un pendiente duplicado

Como responsable de la tienda, quiero eliminar un pedido pendiente duplicado para conservar un único registro del encargo. Origen N-01.

E1 Eliminar duplicado. Dado que los pedidos pendientes 4 y 5 corresponden al mismo encargo, cuando selecciono Eliminar en el pedido 5 y confirmo, entonces el pedido 5 desaparece y el 4 sigue en el listado.

E2 Eliminar un entregado. Escenario de error. Dado que el pedido 6 ya está entregado, cuando envío una solicitud autenticada de eliminación para el pedido 6, entonces el sistema la rechaza y el pedido sigue en Entregados.

### HU-06 Marcar un pedido como entregado

Como responsable de la tienda, quiero marcar un pedido como entregado para que sus valores cuenten en el reporte de ganancias. Origen N-04.

E1 Completar entrega. Dado que el pedido pendiente 7 tiene 2 unidades con costo de $2.000 y precio de $3.500 cada una, cuando pulso Entregar en el pedido 7, entonces el pedido pasa a Entregado y sus 2 unidades aparecen en el reporte de ganancias.

E2 Repetir entrega. Escenario de error. Dado que el pedido 7 ya está entregado, cuando envío otra solicitud autenticada de entrega para el mismo pedido, entonces el sistema la rechaza y las 2 unidades se cuentan una sola vez.

### HU-07 Consultar y descargar ganancias

Como responsable de la tienda, quiero obtener el reporte de ganancia bruta para revisar el resultado de mis entregas. Origen N-04.

E1 Ganancia en pantalla y CSV. Dado que hay un solo pedido entregado de 2 cuadernos con costo unitario de $2.000 y precio unitario de $3.500, cuando abro Reportes y descargo el CSV de ganancias, entonces ambos muestran $7.000 en ventas, $4.000 de costo y $3.000 de ganancia bruta.

E2 Entrega sin costo ni precio. Escenario de error. Dado que el único pedido entregado tiene 2 cuadernos de la versión anterior sin costo ni precio, cuando abro el reporte de ganancias, entonces el sistema avisa que hay 2 unidades sin precios y deja sus importes fuera del total.

### HU-08 Consultar y descargar unidades por producto

Como responsable de la tienda, quiero obtener el reporte de unidades por producto para conocer cuánto está pendiente y cuánto se entregó. Origen N-05.

E1 Agrupación por artículo. Dado que hay 3 unidades pendientes de CUADERNOS y 2 entregadas de Cuadernos, cuando abro el reporte de productos y descargo el CSV, entonces ambos muestran una sola fila con 3 unidades pendientes y 2 entregadas.

E2 Descarga sin autorización. Escenario de error. Dado que existe el pedido 1 de Cuadernos y la sesión se cerró, cuando intento abrir la dirección del CSV de productos, entonces el sistema me dirige a Iniciar sesión sin descargar el archivo.

## 5. Requisitos no funcionales

Clasificación según el modelo de ocho características de ISO/IEC 25010:2011 utilizado en la actividad.

| ID | Requisito | Característica | Cómo se verifica |
| --- | --- | --- | --- |
| RNF-01 | Los pedidos registrados se conservan después de cerrar y volver a iniciar Flask. | Fiabilidad | Registrar un pedido, reiniciar Flask y verificar el mismo ID, estado y fecha. |
| RNF-02 | Las contraseñas de los usuarios se almacenan como hash en SQLite. | Seguridad | Crear una cuenta ficticia. Comprobar que la base contiene el hash y que la clave permite ingresar. |
| RNF-03 | El proyecto arranca en Windows desde una carpeta con Python 3.10 o superior y las dependencias del archivo requirements.txt. | Portabilidad | Extraer en otra carpeta, instalar dependencias, crear usuario y abrir el formulario en 127.0.0.1:8000. |

## 6. Priorización y trazabilidad

### Priorización MoSCoW

| Historia | Prioridad | Razón |
| --- | --- | --- |
| HU-01 | Must | Controla el acceso a pedidos y reportes. |
| HU-02 | Must | Es el punto de entrada de los encargos. |
| HU-03 | Must | Permite localizar el trabajo pendiente. |
| HU-04 | Should | Resuelve el cambio de fecha del caso principal. |
| HU-05 | Should | Permite corregir duplicados sin perder el historial. |
| HU-06 | Must | Define cuándo entran los pedidos al cálculo. |
| HU-07 | Should | Apoya la revisión del negocio a partir de las entregas. |
| HU-08 | Should | Resume cantidades por artículo para el seguimiento. |

Must 4 · Should 4 · Could 0 · Won’t 0. Los Must representan el 50 % (4 de 8).

## 6. Matriz de trazabilidad

| Necesidad | Historia o RNF | Criterio | Prueba prevista |
| --- | --- | --- | --- |
| N-01 | HU-02 | E1 y E2 | Registrar 6 unidades y rechazar un intento con 0. |
| N-01 | HU-03 | E1 y E2 | Filtrar pendientes y repetir la consulta tras cerrar sesión. |
| N-01 | HU-04 | E1 y E2 | Guardar 28/11/2026 y rechazar 31/11/2026. |
| N-01 | HU-05 | E1 y E2 | Eliminar el duplicado pendiente y bloquear el borrado de un entregado. |
| N-02 | RNF-01 | Reinicio y consulta | Comparar ID, estado y fecha antes y después de reiniciar. |
| N-03 | HU-01 / RNF-02 | E1, E2 y hash | Probar ambas claves y revisar el valor almacenado en SQLite. |
| N-04 | HU-06 | E1 y E2 | Entregar una vez y comprobar que no se duplique el total. |
| N-04 | HU-07 | E1 y E2 | Comparar pantalla con CSV y comprobar el aviso de precios faltantes. |
| N-05 | HU-08 | E1 y E2 | Agrupar variantes del artículo y bloquear la descarga sin sesión. |
| N-06 | RNF-03 | Arranque local | Instalar, crear una cuenta y abrir la aplicación desde otra carpeta. |

## 7. Uso de IA

Qué hizo la IA. ChatGPT ayudó a delimitar el CRUD, formular historias, redactar escenarios con datos concretos y organizar la matriz. También ayudó a convertir las solicitudes sobre reportes en ejemplos con unidades y valores en pesos.

Decisiones del proyecto. Pedí que el proyecto se pudiera ejecutar en VS Code y que incluyera acceso, ganancias y productos. Probé el aplicativo en mi computador y confirmé que pude entrar después de crear un usuario.

Ideas y correcciones. No convertí los pagos en línea, el inventario físico ni la utilidad neta en requisitos. Para esta versión, los reportes muestran unidades pedidas y ganancia bruta. Dejé por validar si el cliente necesita esos otros alcances. La verificación técnica se apoyó en el código y en las cinco pruebas automatizadas ejecutadas. La revisión frente a la guía confirmó el número de historias y de escenarios. La validación de las necesidades con palabras del cliente queda pendiente.

## 8. Preguntas pendientes

Apertura · 2 min. «Estoy documentando una aplicación de pedidos para mi seminario. ¿Me autorizas a grabar la conversación? ¿Me autorizas a usar la transcripción anonimizada con ayuda de IA?»

Conversación · 11 min. Dedicar 4 minutos a P-01 y P-02, 4 minutos a P-03 y P-04 y 3 minutos a P-05 y P-06. Pedir un ejemplo concreto por bloque.

| ID | Pregunta para el cliente | Relacionada con |
| --- | --- | --- |
| P-01 | Cuéntame cómo recibes un pedido. ¿Qué datos anotas y quién los consulta? | N-01 · HU-02 y HU-03 |
| P-02 | ¿Qué haces hoy si cambia la fecha, se duplica un pedido o lo entregas? | N-01 y N-04 · HU-04 a HU-06 |
| P-03 | ¿Quién debería acceder a pedidos y reportes? ¿Cada persona necesita su propia cuenta? | N-03 · HU-01 |
| P-04 | ¿Cómo calculas la ganancia y en qué momento cuentas una venta? ¿Qué haces si te falta un costo? | N-04 · HU-07 |
| P-05 | ¿Qué te interesa ver por producto? ¿Unidades pedidas, entregadas o inventario disponible? | N-05 · HU-08 |
| P-06 | ¿En qué equipo se usaría? ¿Qué datos necesitas conservar si lo cierras o cambias de equipo? | N-02 y N-06 · RNF-01 y RNF-03 |

### Cierre de la entrevista

Reservar 2 minutos para leer el resumen de las necesidades y confirmar qué significan ganancias y productos para el cliente. Completar el registro y usar las frases textuales para validar la sección 3.

### Registro de la entrevista

Datos. Fecha __________   Duración real ______ min   Rol __________________

Participante. Cliente real o compañero que representa al cliente __________________

Autorización. Grabación __________   Uso de transcripción con IA __________

| ID | Cita textual y minuto aproximado |
| --- | --- |
| N-01 |  |
| N-02 |  |
| N-03 |  |
| N-04 |  |
| N-05 |  |
| N-06 |  |
