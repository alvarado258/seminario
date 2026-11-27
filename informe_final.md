---
title: "Informe final del proyecto integrador"
subtitle: "Pedidos por Encargo"
date: "27 de noviembre de 2026"
lang: es
geometry: [letterpaper, top=0.83in, bottom=0.83in, left=0.92in, right=0.92in]
fontsize: 11pt
colorlinks: true
linkcolor: black
urlcolor: black
---

**Seminario de IA aplicada al ciclo de vida del software**\
**Estudiante:** identificado en el aula virtual.\
**Repositorio:** [alvarado258/seminario](https://github.com/alvarado258/seminario)

## 1. Resumen

Pedidos por Encargo es una aplicación web local para registrar pedidos, consultar el trabajo pendiente, confirmar entregas y exportar reportes de productos y ganancia bruta. Usé ChatGPT para delimitar el alcance y documentar los requisitos y la arquitectura. Codex apoyó la implementación, la revisión, las pruebas y la operación. Contrasté las sugerencias con criterios escritos, código y resultados reproducibles. La suite aprobó 63 pruebas y un simulacro de recuperación conservó un pedido y el resultado del CSV. La validación de necesidades con un cliente sigue pendiente. [Propuesta] · [Bitácora] · [Ejecución local].

## 2. Problema y usuario

El usuario previsto es el responsable de una tienda pequeña que recibe encargos, corrige fechas y confirma entregas. La propuesta parte de una situación por validar: cuando las anotaciones quedan repartidas, resulta difícil saber qué preparar y reconstruir la ganancia de los pedidos entregados. El proyecto reúne esas operaciones en un listado que filtra por estado y plazo. El alcance incluye acceso con cuenta y exportación CSV desde un equipo. [Propuesta].

La solicitud de agregar acceso y reportes surgió en la conversación del proyecto. Sirve como trazabilidad provisional para formular ocho historias. La entrevista aún no se realizó. El guion prevé confirmar cómo se registran pedidos, quién necesita acceso y qué espera ver la tienda al consultar ganancias y productos. Los criterios y la priorización siguen sujetos a esa validación. [Requisitos] · [Prompts de requisitos].

**Pregunta de sustentación**\
¿Cómo usé la IA en cada fase del ciclo de vida y qué evidencia muestra que verifiqué sus respuestas?

\newpage

## 3. La IA en el ciclo de vida

| Módulo y fase | Qué hice con IA | Herramienta | Evidencia | Cómo verifiqué |
|---|---|---|---|---|
| 1. Fundamentos | Delimité la propuesta a un CRUD local. | ChatGPT | [Propuesta] · [Commit documental] | Contrasté las operaciones con el formulario y el listado. |
| 2. Requisitos | Redacté ocho historias y preparé el guion. | ChatGPT | [Requisitos] · [Prompts de requisitos] | Revisé dieciséis escenarios y marqué las citas del chat como provisionales. |
| 3. Diseño | Comparé tres arquitecturas y revisé las vistas C4. | ChatGPT | [Diseño] · [ADR-001] | Recalculé la matriz y contrasté los contenedores con el código. |
| 4. Código | Implementé HU-02 y revisé el acceso con asistencia. | Codex | [Commit HU-02] · [Revisión de seguridad] | Corrí las pruebas antes y después del código y contrasté los hallazgos con el diff. |
| 5. Pruebas | Convertí particiones, límites y decisiones en casos parametrizados. | Codex | [Casos] · [Registro de pruebas] · [Commit de pruebas] | Calculé los esperados antes de ejecutar. Cuatro mutaciones controladas produjeron fallos. |
| 6. Operación | Preparé CI y un protocolo de respaldo y recuperación. | Codex | [Operación] · [Commit de CI] · [Ejecución local] | Comprobé integridad, ID, estado, fecha y CSV de la base recuperada. |

### Criterios usados para aceptar una sugerencia

Una historia requería un origen trazable y un resultado observable. Una decisión de diseño debía ajustarse al escenario de un equipo. Una prueba debía distinguir una respuesta correcta de una incorrecta. Para operación se exigió recuperar un respaldo en una ruta separada y comprobar sus resultados. La bitácora reúne el propósito, la decisión tomada y la evidencia. [Bitácora].

\newpage

## 4. Verificación: lo que la IA hizo mal y cómo lo encontré

### Caso 1. Una explicación de SQLite sin criterio de reinicio

**Fase: requisitos.** La primera respuesta explicaba que SQLite conservaría un cambio de fecha. Al revisar el requisito encontré que faltaba describir el reinicio y qué valores comparar. Redacté RNF-01 como un procedimiento: guardar, reiniciar y comparar ID, estado y fecha. El simulacro de recuperación reutilizó esos tres datos. [Prompts de requisitos] · [Commit documental] · [Ejecución local].

### Caso 2. SQLite fuera del límite y los CSV como servicio separado

**Fase: diseño.** El borrador ubicaba SQLite en el diagrama de contexto y separaba los CSV como un servicio. Revisé el nivel de cada vista contra ADR-001 y las rutas de Flask. SQLite quedó dentro del sistema en el diagrama de contenedores. Flask quedó a cargo de los CSV. El commit de consolidación incorpora el documento corregido y su registro de prompts. [Diseño] · [Código de reportes] · [Commit documental].

### Caso 3. El formulario ocultaba una fecha con espacios

**Fase: implementación.** El primer borrador dejaba al formulario el recorte de los datos. El caso test_recorta_espacios_en_los_campos llamó directamente a registrar_pedido y obtuvo ValueError con una fecha válida rodeada de espacios. Agregué el recorte antes de validar, dentro de la función. Las 14 pruebas de esa versión pasaron sin cambiar la prueba original. [Prueba de HU-02] · [Bitácora] · [Commit HU-02].

### Caso 4. Una aserción aproximada para montos enteros

**Fase: pruebas.** La IA sugirió aproximar 3.000 COP en R02. La regla calcula montos enteros: dos unidades a 3.500, con costo de 2.000 cada una, dan 7.000 de venta, 4.000 de costo y 3.000 de ganancia bruta. Exigí cifras y contadores exactos. Reejecuté M04 en una copia temporal: sumar el costo produjo cuatro fallos. Una vez restaurado informes.py, pasaron los 40 casos del archivo. [Registro de pruebas] · [Commit de pruebas] · [Reejecución M04].

\newpage

## 5. Estado final del sistema

**Arquitectura.** Flask y Jinja2 sirven la interfaz mediante HTTP local en 127.0.0.1:8000. La aplicación administra el acceso, los formularios y los reportes. SQLite guarda dos tablas independientes de usuarios y pedidos. Los totales se calculan al consultar. La opción Flask y SQLite obtuvo 70 de 70 frente a 58 y 49. La misma opción conservó la ventaja al bajar el peso de portabilidad. Los pesos corresponden al alcance académico de un equipo. [ADR-001] · [Diseño].

| Historia Must | Estado | Evidencia |
|---|---|---|
| HU-01. Ingresar al sistema | Implementada. Una clave inválida devuelve 401. Los reportes requieren sesión. | [Acceso y reportes] |
| HU-02. Registrar un pedido | Implementada. Un pedido válido inicia Pendiente. La cantidad cero se rechaza. | [Prueba de HU-02] |
| HU-03. Consultar por estado | Implementada. Las tarjetas filtran pendientes, vencidos, entregas de hoy y entregados. | [Filtro de pedidos] |
| HU-06. Marcar como entregado | Implementada. La transición solo aplica a pendientes. | [Ruta de entrega] |

La actualización del panel está en el [Commit de tarjetas]. También se implementaron la edición y eliminación de pendientes y las descargas de productos y ganancias. El reporte de productos agrupa las unidades por nombre de artículo. La ganancia bruta incluye las entregas con precios completos. [Código de reportes] · [Acceso y reportes].

**Pruebas y pipeline.** La ejecución local registró Ruff en verde, 63 pruebas aprobadas y una recuperación que conservó el pedido y reprodujo 3.000 COP de ganancia bruta. Cuarenta casos cubren validación de pedidos, importes y agregación. Repetí esos controles sobre la versión con tarjetas. La publicación del workflow y la primera corrida remota quedan pendientes de confirmación. [Verificación de tarjetas] · [Workflow] · [GitHub Actions].

**Pendientes.** Falta la entrevista y la aceptación con una tienda. El respaldo se ensayó con datos sintéticos. Las copias programadas y el acceso desde varias cajas quedan para una etapa posterior, si se confirma esa necesidad. [Requisitos] · [Operación].

\newpage

## 6. Reflexión ética y legal

| Principio | Decisión en el proyecto | Evidencia |
|---|---|---|
| Datos personales | El pedido registra artículo, cantidad, fecha, estado y precios. La cuenta guarda nombre de usuario y hash. Si el nombre identifica a una persona, es un dato personal. La demostración usa una cuenta ficticia y una base temporal. | [Acceso] · [Simulacro] |
| Sesgo | Probé mayúsculas, espacios, ñ, tildes y apóstrofos. Agrupar por nombre puede unir productos diferentes con igual descripción. Antes de incorporar un catálogo, validaría esas variantes con el operador. | [Casos] |
| Transparencia | El reporte distingue la ganancia bruta y las unidades entregadas sin precios. La bitácora identifica cuándo intervino la IA y qué se revisó. | [Vista de reportes] · [Bitácora] |
| Responsabilidad | El operador contrasta las cifras y reporta incidentes. El mantenedor verifica el código y usa una copia antes de intervenir la base. La autorización de cambios corresponde al responsable humano. | [Operación] |
| Propiedad intelectual y política de uso | Declaré la asistencia de ChatGPT y Codex e identifiqué las bibliotecas externas con sus versiones. Para redistribuir código o recursos incorporados, el mantenedor debe verificar las licencias y permisos aplicables. | [Bitácora] · [Dependencias] |

**Ley 1581 de 2012.** Si la tienda usa identificadores personales, debe informar la finalidad, aplicar seguridad y confidencialidad y solicitar autorización cuando corresponda. Los artículos 4, 9, 12 y 17 orientan esas decisiones. Antes de la adopción, el aviso debería indicar quién administra los datos, para qué los usa y cómo ejercer los derechos sobre ellos. [Ley 1581 de 2012].

**Dilema.** Convertir un precio ausente en cero simplifica el cálculo, pero puede distorsionar el resultado. Decidí mantener la entrega, mostrar sus unidades sin precios y dejar su aporte monetario pendiente hasta completar los valores. R06 conserva los ceros registrados y R03 a R05 discriminan la ausencia de uno o ambos valores. [Código de reportes] · [Registro de pruebas].

\newpage

## 7. Aprendizajes

La secuencia de HU-02 me enseñó a escribir primero un contrato y una prueba que falle de forma reproducible. Probar la función directamente reveló un error que el formulario ocultaba. En reportes, la tabla de decisión permitió distinguir cero y ausencia antes de generar código de pruebas. Al principio confié demasiado en las explicaciones de la IA sobre persistencia. Especificar el reinicio y comparar los valores dio una forma verificable de aceptarlas. [Inicio de HU-02] · [Prompts de requisitos] · [Registro de pruebas].

En otro proyecto entrevistaría primero al usuario, acordaría un ejemplo de aceptación con él y prepararía CI desde el primer incremento. Antes de una puesta en marcha practicaría la recuperación con datos sintéticos y confirmaría el resultado desde la interfaz. [Requisitos] · [Despliegue] · [Operación].

## 8. Anexos

| Evidencia | Contenido |
|---|---|
| [Bitácora] | Prompts, decisiones, verificaciones y límites del cierre. |
| [Índice por módulo] | Propuesta, requisitos, C4, ADR, revisión, plan de pruebas, despliegue y operación. |
| [Revisión de seguridad] | Hallazgos confirmados, ajustes y comprobaciones defensivas. |
| [Pruebas automatizadas] | Reglas de negocio, persistencia, acceso y reportes. |
| [Ejecución local] | Resultado reproducible de los controles con el commit probado. |
| [Reejecución M04] | Cuatro fallos con la fórmula alterada y recuperación de los 40 casos de reglas. |
| [GitHub Actions] | Registro de ejecuciones remotas de la rama principal. |

[Propuesta]: https://github.com/alvarado258/seminario/blob/main/docs/01-propuesta.md
[Bitácora]: https://github.com/alvarado258/seminario/blob/main/bitacora_ia.md
[Requisitos]: https://github.com/alvarado258/seminario/blob/main/docs/02-requisitos.md
[Prompts de requisitos]: https://github.com/alvarado258/seminario/blob/main/docs/02-bitacora-requisitos.md
[Commit documental]: https://github.com/alvarado258/seminario/commit/0549e05
[Diseño]: https://github.com/alvarado258/seminario/blob/main/docs/03-diseno.md
[ADR-001]: https://github.com/alvarado258/seminario/blob/main/docs/03-adr-001.md
[Inicio de HU-02]: https://github.com/alvarado258/seminario/commit/7b8c2bd
[Commit HU-02]: https://github.com/alvarado258/seminario/commit/12a1702
[Prueba de HU-02]: https://github.com/alvarado258/seminario/blob/main/tests/test_registrar_pedido_hu02.py
[Revisión de seguridad]: https://github.com/alvarado258/seminario/blob/main/revision_seguridad.md
[Casos]: https://github.com/alvarado258/seminario/blob/main/tests/test_reglas_semana7.py
[Commit de pruebas]: https://github.com/alvarado258/seminario/commit/6c5d3e7
[Registro de pruebas]: https://github.com/alvarado258/seminario/blob/main/registro_pruebas.md
[Operación]: https://github.com/alvarado258/seminario/blob/main/docs/06-operacion.md
[Despliegue]: https://github.com/alvarado258/seminario/blob/main/docs/06-despliegue.md
[Ejecución local]: https://github.com/alvarado258/seminario/blob/main/docs/evidencias/verificacion-local.txt
[Reejecución M04]: https://github.com/alvarado258/seminario/blob/main/docs/evidencias/mutacion-m04.txt
[Commit de CI]: https://github.com/alvarado258/seminario/commit/f3442df
[Código de reportes]: https://github.com/alvarado258/seminario/blob/main/informes.py
[Acceso y reportes]: https://github.com/alvarado258/seminario/blob/main/tests/test_acceso_reportes.py
[Filtro de pedidos]: https://github.com/alvarado258/seminario/blob/main/app.py#L73-L125
[Ruta de entrega]: https://github.com/alvarado258/seminario/blob/main/app.py#L174
[Workflow]: https://github.com/alvarado258/seminario/blob/main/.github/workflows/ci.yml
[GitHub Actions]: https://github.com/alvarado258/seminario/actions
[Acceso]: https://github.com/alvarado258/seminario/blob/main/auth.py
[Simulacro]: https://github.com/alvarado258/seminario/blob/main/scripts/verificar_operacion.py
[Vista de reportes]: https://github.com/alvarado258/seminario/blob/main/templates/reportes.html
[Dependencias]: https://github.com/alvarado258/seminario/blob/main/requirements.txt
[Ley 1581 de 2012]: https://www.cancilleria.gov.co/sites/default/files/Normograma/docs/ley_1581_2012.htm
[Índice por módulo]: https://github.com/alvarado258/seminario/blob/main/docs/README.md
[Pruebas automatizadas]: https://github.com/alvarado258/seminario/tree/main/tests
[Commit de tarjetas]: https://github.com/alvarado258/seminario/commit/f5e694704b111627a76693daa07444c4f0902bca
[Verificación de tarjetas]: https://github.com/alvarado258/seminario/blob/main/docs/evidencias/verificacion-tarjetas.txt
