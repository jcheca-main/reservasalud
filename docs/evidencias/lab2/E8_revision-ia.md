Herramienta: ChatGPT/Codex | Fecha: 2026-12-15 | Contexto: revisión en chat

Prompt: Actúa como revisor senior de código Python. Revisa este archivo como si fuera un Pull Request. Para cada problema indica: línea, principio o regla que incumple, gravedad (alta, media, baja) y una propuesta concreta de cambio. Incluye diseño (SOLID), seguridad, pruebas y estilo.

## Revisión de `src/citas_api/servicio_citas.py`

1. **SRP — demasiadas responsabilidades, líneas 29–38, 67–141, 143–174 y 176–202. Gravedad: alta.** `ServicioCitas` configura la base de datos, crea tablas, valida solicitudes, asigna profesionales, persiste citas, envía SMS y prepara el historial. Estos motivos de cambio distintos hacen que una modificación en una responsabilidad pueda afectar a las demás. Propongo separar reglas de dominio, casos de uso y adaptadores de persistencia y notificación.

2. **Acoplamiento al transporte HTTP, líneas 12, 70–87, 111 y 149–158. Gravedad: alta.** La lógica del servicio lanza `HTTPException`, por lo que las reglas de negocio conocen FastAPI. Esto dificulta reutilizar los casos de uso desde otra interfaz y probar errores sin el framework. Propongo usar excepciones de dominio y traducirlas a respuestas HTTP en la capa API.

3. **Regla duplicada y OCP/DRY, líneas 15 y 88–91. Gravedad: media.** `DURACIONES` contiene la duración de cada especialidad, pero `reservar` vuelve a decidirla con un `if` y un `else`. Si se añade una especialidad con duración distinta de 30 o 45 minutos, el diccionario la aceptará y el servicio le asignará 30. Propongo calcular el fin usando `DURACIONES[esp]`.

4. **Inversión de dependencias, líneas 30–38, 131–133, 172–174, 80, 153 y 155. Gravedad: media.** El servicio crea el motor SQL, abre conexiones SMTP y consulta el reloj del sistema directamente. Esto dificulta sustituir esas dependencias por dobles en pruebas. La dependencia directa de `datetime.now()` también complica comprobar de forma estable la regla de las 24 horas. Propongo inyectar puertos de repositorio, notificación y reloj desde la raíz de composición.

5. **Comprobación incompleta de solapamientos, líneas 100–105. Gravedad: alta.** La búsqueda de ocupación compara solo `inicio = :i`; por eso una cita que empieza a las 10:15 no detecta una cita de cardiología del mismo profesional que empieza a las 10:00 y dura 45 minutos. Propongo comprobar la intersección de intervalos y proteger también la asignación ante solicitudes concurrentes. El comportamiento de 10:00/10:15 está fijado por una prueba de caracterización y registrado en el Issue #12; no cambiarlo durante este laboratorio.

6. **Posible doble asignación concurrente, líneas 98–119. Gravedad: alta.** La transacción comprueba que el profesional esté libre y después inserta la cita, pero no bloquea esa franja ni se observa una restricción de base de datos que impida dos inserciones concurrentes. Dos solicitudes simultáneas podrían leer el mismo estado libre y asignar ambas citas al mismo profesional. Propongo proteger la reserva con una restricción o mecanismo de bloqueo transaccional y añadir una prueba de concurrencia.

7. **Consultas N+1 en el historial, líneas 187–191. Gravedad: baja.** El método consulta las citas y luego ejecuta una consulta adicional por cada cita para obtener el nombre del profesional. Esto aumenta el número de consultas al crecer el historial. Propongo obtener los datos mediante un `JOIN`. La severidad depende del volumen real de citas esperado.

8. **Encadenamiento de excepciones B904, líneas 76–79. Gravedad: baja.** Al capturar `ValueError`, el método lanza `HTTPException` sin indicar la relación con la excepción original. Ruff ya señaló esta regla. Propongo usar `raise ... from err` o `raise ... from None`, según se quiera conservar u ocultar el contexto.

9. **Cierre de SMTP si ocurre un error, líneas 131–133 y 172–174. Gravedad: media.** Si `send_message` lanza una excepción, `quit()` no se ejecuta y la conexión podría quedar abierta. Propongo usar el administrador de contexto SMTP o garantizar el cierre en un bloque `finally`.

### Revisión de seguridad

La consulta actual de `historial` usa el parámetro `:telefono` y envía el valor aparte en `{"telefono": tel}` (líneas 179–185). En este código no veo la interpolación SQL que se detectó antes de la corrección. La prueba de regresión de inyección SQL debe seguir comprobándolo.

### Revisión de pruebas

Las pruebas de caracterización cubren reservas, horarios, cancelación, historial y la inyección SQL. Para la Parte G convendría añadir pruebas unitarias con dobles para repositorio, notificador y reloj, además de una prueba de concurrencia si se aborda el riesgo de doble asignación.