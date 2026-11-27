# Ensayo de sustentación

| Minuto acumulado | Diapositiva | Qué decir y mostrar |
|---|---|---|
| 0:00–1:00 | 1. Problema | Explica quién prepara los pedidos y por qué conviene registrar fecha, cantidad y estado en un solo lugar. Aclara que la entrevista queda pendiente. |
| 1:00–2:00 | 2. Arquitectura | Sigue el flujo operador, navegador, Flask y SQLite. Explica por qué un archivo local sirve para un equipo. Abre el ADR si te preguntan por escalamiento. |
| 2:00–3:30 | 3. Módulos 1 a 3 | Nombra la propuesta, RNF-01 y el ajuste C4. Abre la ficha de prompts de requisitos o el prompt 02 de diseño. |
| 3:30–5:00 | 4. Módulos 4 a 6 | Muestra los commits rojo y verde, los casos parametrizados y la restauración. Abre Actions y muestra el resultado del commit de entrega si ya terminó. |
| 5:00–8:00 | 5. Verificación | Explica R02 y calcula 7.000 menos 4.000. Muestra el registro M04, señala los cuatro fallos y el resultado restaurado. Ejecuta la prueba del caso R02 en vivo. |
| 8:00–9:00 | 6. Ética | Según el caso, distingue cero capturado de información ausente. Explica la cuenta local, los datos sintéticos y el alcance del aviso de privacidad. |
| 9:00–10:00 | 7. Aprendizajes | Resume por qué harías la entrevista y CI antes. Cierra con la diferencia entre leer una sugerencia y demostrar que una regla se cumple. |

Para la demostración, deja abiertas la bitácora, Actions y una terminal en la carpeta del proyecto. Usa el Python del entorno virtual.

```powershell
python -m pytest -q "tests/test_reglas_semana7.py::test_decisiones_del_resumen[R02]"
```

## Preguntas para cuatro minutos

- **¿Dónde se guarda el pedido?** Explica cómo registrar_pedido normaliza y valida, hace el INSERT parametrizado y devuelve el ID. La ruta controla la transacción.
- **¿Qué detectó el caso R02?** El reporte con 7.000 COP en ventas y 4.000 COP en costos debe devolver 3.000 COP. Con la mutación devuelve 11.000 y falla el esperado.
- **¿Qué dato personal podría existir?** El nombre de usuario si identifica a alguien. La cuenta de demostración es ficticia. SQLite almacena el hash y el operador debe limitar acceso a la base.
- **¿Podrías mantener el proyecto sin la IA?** Señala README, contrato, ADR, pruebas y procedimiento de recuperación. Explica qué comando ejecutarías y qué evidencia revisarías antes de publicar.
