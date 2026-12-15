# Revisión estructural de `servicio_citas.py`

Revisión del servicio heredado antes de refactorizarlo a puertos y adaptadores.

| Principio o code smell | Líneas | Severidad | Comentario de revisión |
|---|---:|---|---|
| SRP: demasiadas responsabilidades | 29–38, 67–141, 143–174, 176–202 | Alta | `issue (blocking): ServicioCitas configura la base de datos, crea tablas, valida solicitudes, asigna profesionales, persiste citas, envía SMS y prepara resultados. Hay varios motivos independientes para cambiar esta clase. Propongo separar reglas de dominio, casos de uso y adaptadores de persistencia y notificación. |
| Dependencia de FastAPI en el servicio | 12, 70–87, 111, 150–158 | Alta | `issue (blocking): las reglas del servicio lanzan HTTPException, por lo que la lógica de negocio conoce el transporte HTTP. Esto dificulta reutilizarla desde otra interfaz y probar errores de dominio sin FastAPI. Propongo usar excepciones de dominio y traducirlas a códigos HTTP en la capa API. |
| Regla de duración duplicada; OCP/DRY | 15, 88–91 | Media | `suggestion (non-blocking): DURACIONES ya define la duración de cada especialidad, pero reservar vuelve a decidirla con un if y un else. Si se añade una especialidad de 60 minutos, la validación la aceptará y aquí recibirá 30. Propongo calcular el fin usando `DURACIONES[esp]`. |
| Dependencias externas creadas directamente; DIP | 30–38, 131–133, 172–174, 80, 153, 155 | Media | `suggestion (non-blocking): ServicioCitas crea el motor SQL, abre conexiones SMTP y consulta el reloj del sistema directamente. Esto dificulta sustituir esas dependencias por dobles en pruebas; la regla de cancelación también depende de la hora exacta de ejecución. Propongo inyectar puertos de repositorio, notificación y reloj desde la raíz de composición. |
| Consulta adicional por cada cita; N+1 | 187–190 | Baja | `suggestion (non-blocking): el historial hace una consulta para obtener las citas y luego otra consulta de profesional por cada fila. El número de consultas crece con el historial. Propongo obtener los datos con un JOIN en una única consulta. |

## Auditoría de la revisión con IA

| # | Hallazgo de la IA | Clasificación | Prueba |
|---:|---|---|---|
| 1 | `ServicioCitas` tiene demasiadas responsabilidades. | Correcto | Las líneas 29–202 reúnen configuración, creación de tablas, validación, persistencia, notificaciones y consulta del historial. |
| 2 | El servicio está acoplado a FastAPI por `HTTPException`. | Correcto | Importación en línea 12 y excepciones lanzadas desde `reservar` y `cancelar`, por ejemplo en las líneas 70–87 y 149–158. |
| 3 | La duración se mantiene en dos sitios. | Correcto | `DURACIONES` está en la línea 15, mientras que las líneas 88–91 vuelven a decidir entre 45 y 30 minutos. |
| 4 | Las dependencias externas y el reloj se crean o consultan directamente. | Correcto | `create_engine` en líneas 30–38, SMTP en líneas 131–133 y 172–174, y `datetime.now()` en líneas 80, 153 y 155. La bitácora registra que la regla de 24 horas no es determinista con el reloj actual. |
| 5 | La comprobación de ocupación no detecta citas que se solapan con otra hora de inicio. | Correcto | La prueba `test_cardiologia_a_las_1015_se_asigna_aunque_solape_con_las_1000` pasa y el comportamiento está registrado en el Issue #12. |
| 6 | Dos peticiones simultáneas podrían asignar el mismo hueco. | Discutible | Las líneas 98–119 hacen la comprobación y la inserción dentro de una transacción, pero no hay una prueba de concurrencia que reproduzca la carrera. Es un riesgo plausible que debe verificarse antes de afirmarlo como fallo observado. |
| 7 | El historial hace una consulta de profesional por cada cita. | Discutible | Las líneas 187–191 muestran una consulta dentro del bucle. El patrón N+1 existe, pero el impacto depende del volumen real del historial, que no hemos medido. |
| 8 | La excepción capturada no se encadena, regla Ruff B904. | Correcto | En las líneas 76–79 se captura `ValueError` y se lanza `HTTPException` sin `from err` ni `from None`; la bitácora también recoge el aviso de Ruff. |
| 9 | Si falla el envío SMTP, `quit()` puede no ejecutarse. | Correcto | En las líneas 131–133 y 172–174, `quit()` aparece después de `send_message` y no está protegido por un `finally` ni por un administrador de contexto. |
| 10 | La inyección SQL ya no aparece en la consulta actual. | Correcto | Las líneas 179–185 usan `:telefono` como parámetro enlazado y E7b registra que la prueba de seguridad pasó. |

### Comparación y comprobación

La revisión estructural inicial se redactó con ayuda de IA y esa ayuda está declarada en `docs/lab2-ia.md`; por eso no la presento como una revisión humana independiente. La revisión de IA añadió, entre otros puntos, el posible riesgo de concurrencia y el cierre SMTP. El solapamiento de citas se confirmó con una prueba y el Issue #12. El riesgo de concurrencia no se ha reproducido y queda como discutible. No medimos con cronómetro cuánto tardaríamos en revisar todos los comentarios; las referencias a código y las pruebas permitieron comprobar varios directamente, mientras que la concurrencia requeriría una prueba específica.
