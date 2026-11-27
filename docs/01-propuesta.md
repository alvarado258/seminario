# CRUD de pedidos por encargo
para una tienda


Ingeniería de Software · Sexto semestre

Fundación Escuela Tecnológica de Neiva Jesús Oviedo Pérez

Seminario en Inteligencia Artificial Aplicada al Ciclo de Vida del Software

Propuesta de proyecto final · Semana 2

## Problema y alcance

Quiero agregar a mi aplicación de tienda una forma de llevar el control de los pedidos por encargo. Por ejemplo, si una persona pide seis cuadernos para el viernes y luego cambia la fecha de entrega al sábado, la fecha actualizada debe quedar guardada y verse al consultar los pedidos pendientes. Así, quien atiende puede saber qué debe preparar y para cuándo.

## Fases del ciclo de vida

En construcción, agregaré una sola página con Flask y HTML básico. Arriba estará el formulario para crear o editar un pedido y abajo el listado con un selector para ver los pendientes o los entregados. Guardaré cada pedido en una única tabla de SQLite con un número, la descripción del artículo, la cantidad, la fecha de entrega y el estado.

Cada pedido nuevo quedará pendiente. Desde la misma pantalla podré corregir la cantidad o la fecha, marcar el pedido como entregado y eliminar un pendiente duplicado. Conservaré los pedidos entregados para consulta.

## Herramienta prevista

Usaré ChatGPT como chatbot en la fase de pruebas para proponer tres casos con pytest. Elegí esta fase porque puedo verificar las reglas del CRUD con resultados concretos. Revisaré los casos propuestos y los ejecutaré con datos ficticios en una base de pruebas.

## Criterio de éxito

Sabré que la IA aportó si las tres pruebas pasan con el código correcto y detectan cada fallo al introducirlo por separado: aceptar una cantidad de cero, perder la fecha editada o permitir eliminar un pedido entregado.

Uso de IA. Usé ChatGPT para concretar el alcance, formular los casos de prueba y revisar la redacción de la propuesta.
