# Documento de diseño del proyecto final

Pedidos por encargo · Seminario de IA aplicada al ciclo de vida del software · Semana 4

Versión 1.0 · 26 de noviembre de 2026

## 1. Contexto y atributos de calidad

Pedidos por encargo permite que el responsable de una tienda inicie sesión, gestione los encargos y descargue reportes de ganancias y productos. La versión evaluada se ejecuta en un equipo Windows mediante un navegador y una aplicación local. Se diseñó para un responsable y un proyecto académico individual. La operación local prescinde de servicios remotos. El volumen y la concurrencia comerciales siguen por validar.

| Atributo | Peso | Respaldo de Semana 3 |
| --- | --- | --- |
| Persistencia de pedidos | 5 | RNF-01. Debe conservar ID, estado y fecha tras reiniciar. |
| Seguridad de credenciales | 5 | RNF-02 y HU-01. Guarda el hash y exige sesión. |
| Portabilidad en Windows | 4 | RNF-03. Arranca desde la carpeta del proyecto con Python y sus dependencias. |

Los pesos son decisiones de diseño de esta entrega. La validación con el cliente sigue pendiente.

## 2. Alternativas y matriz ponderada

A. Flask con SQLite local. Un proceso sirve HTML con Jinja2, gestiona la sesión y genera los CSV. Los datos se guardan en un archivo SQLite en el mismo equipo.

B. Flask con PostgreSQL local. Flask mantiene la interfaz y los reportes. La persistencia requiere instalar y administrar PostgreSQL como servicio independiente en el equipo.

C. SPA con API REST y PostgreSQL. El navegador carga una interfaz JavaScript separada. La API gestiona autenticación y pedidos, y PostgreSQL guarda los registros. El despliegue requiere coordinar tres piezas.

Escala de puntaje de 1, ajuste bajo, a 5, ajuste alto. El total es la suma de peso × puntaje.

| Atributo | Peso | A | B | C |
| --- | --- | --- | --- | --- |
| Persistencia de pedidos | 5 | 5 | 5 | 5 |
| Seguridad de credenciales | 5 | 5 | 5 | 4 |
| Portabilidad en Windows | 4 | 5 | 2 | 1 |
| Total ponderado | 14 | 70 | 58 | 49 |

## 2. Justificación de los puntajes

Las tres alternativas pueden conservar pedidos después de reiniciar y reciben 5 en persistencia. A y B concentran la sesión y el hash en Flask y reciben 5 en seguridad. C puede cumplir el mismo requisito, pero obliga a coordinar el acceso entre la interfaz y la API, por lo que recibe 4. En portabilidad, A se ejecuta desde la carpeta con Python (5), B añade un servicio (2) y C añade servicio, frontend separado y su configuración (1).

Decisión. Elegimos Flask con SQLite local porque conserva los pedidos, centraliza la autenticación y se instala desde la carpeta del proyecto, y sacrificamos la facilidad de escalar a varios equipos y sedes.

Sensibilidad. Si el peso de portabilidad baja de 4 a 1, los totales pasan a 55, 52 y 46. A sigue ganando. Pregunta para el cliente: ¿cuántas personas necesitarán acceder a la misma base al mismo tiempo y desde cuántos equipos?

## 3. Diagramas C4

### 3.1 Contexto del sistema

Trazabilidad. Responsable de la tienda y sistema Pedidos por encargo, HU-01 a HU-08. La interacción ocurre mediante un navegador local.

Corrección del borrador. Se sacó SQLite del nivel de contexto y se dejó una sola relación del responsable con el sistema. La base se representa dentro del límite del sistema en el nivel de contenedores.

### Código fuente Mermaid

```mermaid
C4Context
    Person(operador, "Responsable de la tienda", "Gestiona los encargos")
    System(pedidos, "Pedidos por encargo", "Acceso, pedidos y reportes")
    Rel(operador, pedidos, "Gestiona y consulta", "Navegador")
    UpdateElementStyle(operador, $fontColor="#000000", $bgColor="#F1F3F4", $borderColor="#535C64")
    UpdateElementStyle(pedidos, $fontColor="#000000", $bgColor="#E8EEF2", $borderColor="#535C64")
    UpdateRelStyle(operador, pedidos, $textColor="#000000", $offsetX="-45", $offsetY="-37")
```

## 3.2 Contenedores del sistema

Trazabilidad. La aplicación web cubre HU-01 a HU-08. El archivo SQLite respalda RNF-01 y RNF-02. La instalación local de estos elementos responde a RNF-03.

Corrección del borrador. HTML y los reportes CSV se integraron en la misma aplicación Flask. El acceso a SQLite sale de Flask mediante sqlite3. El navegador actúa como medio de acceso del operador.

### Código fuente Mermaid

```mermaid
C4Container
    Person(operador, "Responsable de la tienda", "Usuario local")
    System_Boundary(sistema, "Pedidos por encargo") {
        Container(web, "Aplicación web", "Flask y Jinja2", "Sesión, pedidos, reportes y CSV")
        ContainerDb(db, "Archivo de datos", "SQLite", "Usuarios y pedidos")
    }
    Rel(operador, web, "Usa la interfaz", "HTTP local")
    Rel(web, db, "Lee y guarda", "sqlite3")
    UpdateElementStyle(operador, $fontColor="#000000", $bgColor="#F1F3F4", $borderColor="#535C64")
    UpdateElementStyle(web, $fontColor="#000000", $bgColor="#E8EEF2", $borderColor="#535C64")
    UpdateElementStyle(db, $fontColor="#000000", $bgColor="#E8EEF2", $borderColor="#535C64")
    UpdateRelStyle(operador, web, $textColor="#000000", $offsetY="-29")
    UpdateRelStyle(web, db, $textColor="#000000", $offsetX="-66", $offsetY="-58")
    UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="2")
```

## 4. ADR principal

| Parte | Contenido |
| --- | --- |
| Título | ADR-001. Aplicación web local con Flask y SQLite |
| Estado | Aceptada para la versión documentada. |
| Contexto | Un equipo Windows, un responsable de tienda y un proyecto académico individual. Los pedidos deben persistir tras reiniciar (RNF-01), las contraseñas se almacenan como hash (RNF-02) y el sistema arranca desde la carpeta del proyecto (RNF-03). La base real de usuarios, el volumen y el presupuesto comercial aún no se han medido. |
| Decisión | Usar un monolito web Flask con HTML generado mediante Jinja2, rutas de formulario y un archivo SQLite local. Servirlo en 127.0.0.1:8000 y generar los CSV en el mismo proceso. |
| Alternativas descartadas | B: Flask con PostgreSQL local exige instalar y mantener un servicio adicional. C: SPA con API REST y PostgreSQL añade compilación, coordinación de despliegues y autenticación entre componentes para un único equipo. |
| Consecuencias | Positivas: instalación en una sola carpeta, persistencia local y una sola aplicación para pedidos, acceso y reportes. Negativas: operación atada a un equipo; una falla del disco compromete el archivo si no existe copia. Se revisará la decisión si se necesitan varias cajas o más escrituras concurrentes. |
| Uso de IA | ChatGPT comparó las tres opciones y ayudó a revisar los diagramas. Se verificaron los pesos contra los RNF y los elementos elegidos contra el código y las pruebas. |

## 5. Modelo de datos

| Entidad y origen | Atributos y claves | Relaciones |
| --- | --- | --- |
| usuarios<br>HU-01, RNF-02 | id INTEGER (PK)<br>nombre TEXT único<br>clave_hash TEXT obligatorio | Sin FK. La aplicación usa id en la sesión para comprobar el acceso. |
| pedidos<br>HU-02 a HU-08, RNF-01 | id INTEGER (PK)<br>articulo TEXT (1–120 caracteres)<br>cantidad INTEGER (>0)<br>fecha_entrega TEXT (ISO, AAAA-MM-DD)<br>estado TEXT (pendiente o entregado)<br>costo_unitario, precio_unitario INTEGER ≥0 (COP) | Sin FK. Los pedidos los gestiona el responsable identificado en la sesión, sin asignación persistida por usuario. |

Cardinalidad persistida: dos entidades independientes. No se modela una relación Usuario–Pedido. Los importes pueden ser nulos en pedidos de una versión anterior y son obligatorios al crear un pedido. Los reportes se calculan al consultar, agrupando pedidos por el nombre normalizado del artículo.

## 6. API e interfaz equivalente

Contrato HTTP de la aplicación existente. Flask recibe formularios HTML y devuelve páginas, redirecciones o CSV. Las rutas de acción reflejan formularios del navegador. Los POST incluyen el campo csrf generado por la sesión. Los cuerpos son ejemplos de campos de formulario.

| Método | Ruta | Origen | Cuerpo o consulta de ejemplo | Estado de éxito y error |
| --- | --- | --- | --- | --- |
| POST | /login | HU-01 | usuario=tienda01; clave=<clave válida>; csrf=<token> | 303 a pedidos; 401 credenciales incorrectas; 400 CSRF inválido. |
| GET | / | HU-03 | Consulta: estado=pendiente | 200 listado; 303 a /login sin sesión. |
| POST | /pedidos | HU-02 | articulo=Cuadernos; cantidad=6; fecha_entrega=2026-11-28; costo_unitario=2000; precio_unitario=3500; csrf=<token> | 303 al listado; 400 datos o CSRF inválidos; 303 a /login sin sesión. |
| GET | /pedidos/{id}/editar | HU-04, HU-07 | Sin cuerpo. Ejemplo: id=1. | 200 formulario; 404 si no existe; 409 si ya entregado con precios; 303 a /login sin sesión. |
| POST | /pedidos/{id}/editar | HU-04, HU-07 | articulo=Cuadernos; cantidad=6; fecha_entrega=2026-11-29; costo_unitario=2000; precio_unitario=3500; csrf=<token> | 303 al listado; 400 datos o CSRF inválidos; 404 sin pedido; 409 conflicto; 303 a /login sin sesión. |
| POST | /pedidos/{id}/eliminar | HU-05 | csrf=<token> | 303 al listado; 409 si el pedido no está pendiente o no existe; 400 CSRF inválido; 303 a /login sin sesión. |
| POST | /pedidos/{id}/entregar | HU-06 | csrf=<token> | 303 al listado; 409 si el pedido no está pendiente o no existe; 400 CSRF inválido; 303 a /login sin sesión. |
| GET | /reportes | HU-07, HU-08 | Sin cuerpo. | 200 página; 303 a /login sin sesión. |
| GET | /reportes/{tipo}.csv | HU-07, HU-08 | Sin cuerpo. Tipo: ganancias o productos. | 200 archivo CSV; 404 tipo inválido con sesión; 303 a /login sin sesión. |
| POST | /logout | HU-01, HU-03 E2, HU-08 E2 | csrf=<token> | 303 a /login; 400 CSRF inválido con sesión. |

Para completar los precios de una entrega antigua, el POST de edición recibe costo_unitario, precio_unitario y csrf. En ese caso conserva el resto de los campos.

## 7. Uso de IA

Estas son las consignas que ChatGPT formuló y aplicó al desarrollar y verificar este documento a partir de la solicitud de Semana 4.

### 01 · Comparar alternativas

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | Propón tres arquitecturas para Pedidos por encargo. Compáralas de 1 a 5 en persistencia, seguridad de credenciales y portabilidad en Windows. Usa pesos 5, 5 y 4 respaldados por RNF-01 a RNF-03. Recalcula si portabilidad baja a 1. |
| Resumen | La comparación planteó Flask con SQLite, Flask con PostgreSQL y una SPA con API REST y PostgreSQL. La opción local con SQLite obtuvo 70 de 70. El recálculo mantuvo a Flask con SQLite como primera opción. |
| Qué se verificó | Calculé los totales de cada escenario. Revisé que cada peso enlazara con un RNF de Semana 3. |
| Problema encontrado | La separación en frontend, API y base exige más configuración para un único equipo. |
| Corrección | Mantuve esa opción en la matriz y justifiqué en el ADR por qué se descarta en esta versión. |

### 02 · Dibujar contexto y contenedores

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | Genera dos diagramas C4 en Mermaid para el monolito local. Identifica responsable, sistema y contenedores. Describe qué intercambian y por qué medio. Verifica el límite del sistema y que los nodos salgan de HU-01 a HU-08 o de los RNF. |
| Resumen | El contexto muestra al responsable y Pedidos por encargo. Los contenedores separan la aplicación Flask del archivo SQLite. Las relaciones indican uso mediante navegador y acceso a los datos mediante sqlite3. |
| Qué se verificó | Revisé los niveles contra ADR-001. Compilé y rendericé ambos códigos Mermaid. |
| Problema encontrado | La primera representación colocaba SQLite en el contexto y trataba los CSV como un servicio separado. |
| Corrección | Moví SQLite a contenedores y dejé los CSV como responsabilidad de Flask. |

## 7. Uso de IA

### 03 · Revisar el modelo de datos

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | Modela las entidades a partir de app.py, auth.py e informes.py. Indica PK, FK, campos obligatorios y cardinalidades. Distingue los precios de pedidos anteriores de los reportes calculados y omite campos sin origen. |
| Resumen | El modelo quedó en dos tablas, usuarios y pedidos. Identifiqué sus claves primarias y la nulidad permitida en precios antiguos. Se describió la agrupación de productos en el momento de elaborar el reporte. |
| Qué se verificó | Comparé el modelo con CREATE TABLE, las columnas añadidas al iniciar y la consulta que alimenta los reportes. |
| Problema encontrado | Una relación entre los usuarios y los pedidos habría requerido un campo que la base actual no guarda. Los totales son resultados, no columnas. |
| Corrección | Declaré que no hay FK de usuario a pedido y documenté el cálculo sin añadir una entidad Producto. |

### 04 · Verificar las rutas y los estados

| Ficha | Contenido |
| --- | --- |
| Herramienta | ChatGPT |
| Prompt exacto | Documenta las rutas Flask existentes. Para cada una, indica método, ruta, historia de origen, campos de formulario y estados observables. Comprueba los errores de acceso, CSRF, credenciales, pedido no encontrado y conflicto de estado. |
| Resumen | La tabla quedó con diez rutas para acceso, pedidos y reportes. Separó las páginas, los formularios y la descarga CSV. Diferenció redirecciones 303, datos inválidos 400, credenciales 401, recurso 404 y conflictos 409. |
| Qué se verificó | Contrasté los decoradores y retornos de app.py, auth.py e informes.py. Probé el listado, el inicio de sesión y las descargas con datos de ejemplo. |
| Problema encontrado | Las respuestas 201 y 204 típicas de algunos contratos REST no representan los resultados de estos formularios. El acceso sin sesión devuelve 303. |
| Corrección | Documenté las rutas y respuestas del servidor actual, incluidos los errores de validación y de estado. |

## 7. Balance del diseño asistido por IA

La IA ayudó a comparar tres opciones para el mismo alcance. Con los requisitos de Semana 3, conservé la persistencia y la seguridad con peso 5 porque un reinicio debe mantener los pedidos y el acceso exige credenciales protegidas. Di 4 a la portabilidad en Windows porque el proyecto se instala desde una carpeta y se opera en un solo equipo. Recalculé ambos escenarios para verificar que la elección de Flask y SQLite se sostiene aunque la portabilidad tenga menos peso.

En los diagramas separé la vista del responsable de la tienda de los elementos internos. Dejé el archivo SQLite dentro del sistema y ubiqué los reportes dentro de Flask. En el modelo no agregué una relación entre usuarios y pedidos porque la implementación solo usa el identificador de usuario en la sesión. Los precios antiguos pueden faltar y los totales se calculan a partir de los pedidos entregados.

La arquitectura conserva la instalación local que ya usa el proyecto. Descarté la API separada y el servicio de base de datos porque agregaban configuración para una instalación de un equipo. El contrato HTTP documenta las redirecciones y los errores que el sistema devuelve. La decisión se puede revisar si se confirma el uso simultáneo desde varias cajas.

Referencia de sintaxis de los diagramas: Mermaid, C4 Diagrams · mermaid.js.org/syntax/c4.html.
