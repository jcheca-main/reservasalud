# ADR-0001: Adoptar arquitectura hexagonal por etapas

- **Estado:** propuesta
- **Fecha:** 2026-12-12
- **Decisores:** responsable de arquitectura, responsable técnico y revisor de seguridad

## Contexto

El servicio de citas concentra reglas de negocio, persistencia, validaciones y respuestas HTTP en `src/citas_api/servicio_citas.py`. La línea base detectó complejidad ciclomática alta en `reservar` (V(G)=13) y un hotspot de SQL Injection en `historial`. El análisis de SonarQube registró 10 incidencias de mantenibilidad, 9 vulnerabilidades y 89 minutos de deuda técnica; la deuda equivale al 0,5 % y la duplicación es 0 % (E4 y E5).

El historial también muestra que Marta Ruiz realizó 8 de los 10 cambios registrados en `servicio_citas.py`. Esa concentración crea riesgo de dependencia de conocimiento. La inyección SQL se reprodujo en el entorno local de pruebas y devolvió citas de varios pacientes.

Necesitamos separar las reglas de negocio de los detalles de HTTP y persistencia, reducir el riesgo de regresiones y facilitar pruebas unitarias sin Docker. Referencias: `docs/evidencias/lab2/E4_20261212T174404Z.txt`, `docs/evidencias/lab2/E5_20261212T180313Z.txt` y el hallazgo de SonarQube en `servicio_citas.py`, función `historial`.

## Opciones consideradas

1. **Arquitectura hexagonal por etapas:** definir puertos para persistencia y notificaciones, mantener el dominio independiente de FastAPI y de la base de datos, e inyectar adaptadores.
2. **Arquitectura por capas tradicional:** separar presentación, servicio y repositorio, manteniendo dependencias directas entre capas.
3. **No refactorizar:** conservar la estructura actual y añadir pruebas de extremo a extremo.

## Decisión

Proponemos adoptar arquitectura hexagonal por etapas. El dominio y los casos de uso no dependerán de FastAPI, SQL ni del proveedor de correo/SMS. La persistencia y las notificaciones se implementarán mediante adaptadores detrás de puertos; las dependencias se proporcionarán desde el punto de composición de la aplicación.

La migración se hará de forma incremental, empezando por el historial de citas y su consulta parametrizada, y conservando el comportamiento público de la API. Cada cambio deberá estar cubierto por pruebas de caracterización o unitarias antes de retirar la implementación anterior.

## Consecuencias

- **Positivas:** las reglas se podrán probar sin Docker; se reducirá el acoplamiento; será más fácil sustituir adaptadores y revisar las consultas; los cambios tendrán límites más claros.
- **Negativas (lo que aceptamos pagar):** habrá más interfaces y archivos; la migración requerirá tiempo y puede añadir complejidad si se crean abstracciones sin una necesidad concreta.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** revisaremos la decisión si, tras migrar los casos de uso principales, las pruebas unitarias siguen necesitando Docker o adaptadores reales, o si aparecen más de dos capas de indirección para una operación sencilla. El objetivo inicial es que `reservar` tenga V(G) ≤ 5 y que el análisis de seguridad no mantenga el hallazgo de inyección SQL en `historial`.
