# Bitácora de prompts y verificación

Pedidos por encargo · Seminario de IA aplicada al ciclo de vida del software · Semana 3

26 de noviembre de 2026

Ocho prompts enviados a ChatGPT durante la definición, el desarrollo y la revisión de la entrega. Se documentan tres usos de la guía: preparar el guion (07), formular historias y criterios (07) y revisar defectos (08). La extracción desde la transcripción queda pendiente de la entrevista.

## Prompt 01 · Precisar el almacenamiento de los pedidos

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | eso lleva base de datos ?? |
| Resumen de la respuesta | ChatGPT indicó que una sola tabla SQLite podía guardar los pedidos en un archivo local. Enumeró los datos básicos de cada pedido y explicó la persistencia con un cambio de fecha de viernes a sábado. |
| Qué se verificó | Se contrastó la respuesta con el archivo de base de datos y con el comportamiento tras reiniciar Flask. El cambio de fecha también se comprueba en la prueba automatizada de persistencia del dato. |
| Defecto encontrado | Omisión. La primera respuesta explicó el ejemplo, pero no propuso un procedimiento de reinicio para aceptarlo. |
| Qué se corrigió | Se agregó RNF-01 con un reinicio explícito y comparación de ID, estado y fecha. |

## Prompt 02 · Reducir el alcance de la interfaz

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | necesito algo que sea rapido |
| Resumen de la respuesta | ChatGPT redujo la propuesta a una pantalla web con formulario y listado. Conservó crear, consultar, editar y eliminar. Propuso el filtro por estado y la regla para conservar los entregados. |
| Qué se verificó | Se revisó que las cuatro operaciones se pudieran explicar y probar por separado. El formulario y el filtro se verificaron contra la plantilla HTML del proyecto. |
| Defecto encontrado | Ambigüedad. «Rápido» podía referirse al tiempo de desarrollo o al tiempo de respuesta de la aplicación. |
| Qué se corrigió | Se concretó el alcance con una pantalla de pedidos. Se evitó convertir la estimación de desarrollo en un requisito de rendimiento. |

## Prompt 03 · Ajustar la propuesta del CRUD

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | si ahora corrige la propuesta |
| Resumen de la respuesta | ChatGPT actualizó el Word de Semana 2 para describir una pantalla en Flask, SQLite y tres pruebas. El alcance se concentró en el registro y seguimiento de pedidos. |
| Qué se verificó | Se revisó que la propuesta, la implementación y las historias coincidan con las tres reglas comprobables: cantidad positiva, cambio de fecha persistente y protección de entregados. |
| Defecto encontrado | Omisión. La versión de Semana 2 resumía tres pruebas y todavía no incluía criterios Gherkin separados para consulta, cambio de estado y borrado. |
| Qué se corrigió | Se desglosaron HU-02 a HU-06 y se asignó a cada historia un escenario válido y otro de error. |

## Prompt 04 · Definir cómo se entrega y ejecuta el proyecto

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | ahora neceesito que me hagas ese proyecto y me lodes en una carpeta para yo correrlo en visual |
| Resumen de la respuesta | ChatGPT entregó una carpeta comprimida, con el código, pruebas y pasos para abrirla en VS Code. La primera guía indicaba iniciar en el puerto 5000. |
| Qué se verificó | Se cotejó la guía con la evidencia de PowerShell. La instalación encontró requirements.txt en la subcarpeta y el servidor funcionó en el puerto 8000. |
| Defecto encontrado | Omisión. La guía inicial no anticipó que al extraer el ZIP podía quedar una carpeta adicional ni contempló el error de puerto observado. |
| Qué se corrigió | RNF-03 indica la carpeta de arranque y usa el puerto 8000 para la prueba de aceptación. |

## Prompt 05 · Precisar quién puede entrar

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | quiero que le metamos mas cositas como un login |
| Resumen de la respuesta | ChatGPT incorporó el acceso y cierre de sesión. Las vistas de pedidos, reportes y descargas quedaron detrás del inicio de sesión. El usuario se puede crear desde la terminal. |
| Qué se verificó | Se contrastó con auth.py y con la prueba de acceso. Se verificaron credenciales incorrectas, redirección sin sesión y almacenamiento mediante hash. |
| Defecto encontrado | Ambigüedad. El pedido de un login no especificaba cuentas individuales ni niveles de acceso. |
| Qué se corrigió | HU-01 define el acceso de un responsable. La decisión sobre cuentas por persona queda como P-03. |

## Prompt 06 · Definir qué cifras muestran los reportes

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | quieo que entregue reportes de ls ganancias y de los productos |
| Resumen de la respuesta | ChatGPT implementó un reporte de ganancia bruta por entregas y otro de unidades por artículo, con exportación CSV. La aplicación permite completar precios de pedidos anteriores. |
| Qué se verificó | Se revisó el cálculo con un ejemplo. Dos unidades a $3.500 con costo unitario de $2.000 dejan $3.000 de ganancia bruta. La prueba compara el reporte y el CSV. |
| Defecto encontrado | Ambigüedad. «Ganancias» podía referirse a utilidad neta y «productos» podía incluir inventario físico. |
| Qué se corrigió | HU-07 define ganancia bruta y HU-08 define unidades de pedidos. La utilidad neta y el inventario quedan para validación en P-04 y P-05. |

## Prompt 07 · Preparar el guion y formular historias y criterios

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | ahora necesito que hagamos este |
| Resumen de la respuesta | A partir de la plantilla adjunta, ChatGPT redactó las preguntas para entrevistar a un responsable de tienda. También convirtió el alcance del proyecto en ocho historias, cada una con un escenario válido y uno de error. |
| Qué se verificó | Se comparó la propuesta con el código del sistema. Se comprobó que los ejemplos incluyeran fechas, cantidades y resultados observables. El guion cubre el registro, el acceso, los reportes y la persistencia. |
| Defecto encontrado | Omisión. En el primer Word las preguntas servían de guion, pero faltaba un formato para anotar el permiso, la duración y las citas textuales. |
| Qué se corrigió | Se añadieron una apertura, tiempos por bloque y una tabla para guardar seis citas de la entrevista. Las citas del chat siguen identificadas como provisionales. |

## Prompt 08 · Revisar defectos frente a la guía

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | eso que me diste cumple con esto? |
| Resumen de la respuesta | ChatGPT comparó los dos documentos Word con el PDF de la actividad. Confirmó el número de historias, criterios y requisitos no funcionales. Detectó que faltaban las citas de una entrevista y que la bitácora no hacía visibles los tres usos exigidos. |
| Qué se verificó | Se revisaron las ocho secciones, los dieciséis escenarios, la trazabilidad, los cuatro Must de ocho posibles y las fichas de la bitácora. Se comprobó que los ejemplos de prueba tuvieran datos concretos. |
| Defecto encontrado | Omisión. La bitácora anterior no registraba explícitamente el uso de la IA para preparar el guion y para revisar los documentos frente a la guía. |
| Qué se corrigió | Se incorporaron las fichas 07 y 08 con los mensajes enviados y la revisión realizada. La entrevista y la verificación de sus citas quedaron pendientes. |

## Resumen de defectos

| Defecto | Cantidad | Ejemplo |
| --- | --- | --- |
| Requisitos inventados | 0 | Los alcances que no tienen respaldo quedaron como preguntas pendientes. |
| Ambigüedades | 3 | El significado de «rápido», el alcance del acceso y lo que debían medir los reportes. |
| Contradicciones | 0 | La corrección del puerto respondió a un error de arranque observado en Windows. |
| Omisiones | 5 | Faltaba un procedimiento de reinicio y un registro para anotar las citas de la entrevista. |

## Reflexión final

La IA ahorró tiempo al convertir el CRUD en historias y escenarios.
Los ejemplos con fechas y cantidades ayudaron a comprobar cada regla.
La mayor dificultad fue interpretar «ganancias» y «productos».
El alcance actual se concretó como ganancia bruta y unidades por artículo.
En la entrevista pediría un ejemplo real de un pedido y su entrega.
También confirmaría con el cliente las cifras que espera ver.
Con su autorización, usaría las frases textuales para revisar la trazabilidad.
