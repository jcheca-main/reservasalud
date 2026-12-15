# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

    ### Qué hice
    - Comprobé el entorno en Ubuntu/WSL2: Python, Git, GitHub CLI, VS Code, Docker, Docker Compose y Make.
    - Publiqué `jcheca-main/reservasalud` en GitHub, conservando el historial y la etiqueta `lab2-inicio`.
    - Protegí `main` con el ruleset `main protegida`, que exige PR y bloquea los push directos.
    - Activé Dependabot y las opciones de seguridad del repositorio.
    - Preparé la declaración de uso de IA y la carpeta de evidencias.
    - Arranqué la API, PostgreSQL y Mailpit con Docker Compose.
    - Reservé citas, consulté el historial y comprobé los avisos capturados por Mailpit.

    ### Qué medí y probé
    - Versiones: Python 3.12.3, Git 2.43.0, GitHub CLI 2.106.0, VS Code 1.148.0, Docker 29.8.1, Compose 5.5.1 y GNU Make 4.3.
    - PostgreSQL y Mailpit quedaron saludables; la API quedó activa.
    - La cita de cardiología respondió 201 y terminó 45 minutos después de su inicio.
    - La cita de dermatología respondió 201 y apareció en el historial; terminó 30 minutos después.
    - Mailpit capturó los avisos de reserva. Son mensajes de correo que simulan SMS; no se envían a móviles reales.
    - Tres solicitudes inválidas respondieron 422:
    - Especialidad desconocida: `Especialidad desconocida`.
    - Teléfono no válido: `Teléfono no válido`.
    - Fecha pasada: `No se puede reservar en el pasado`.

    ### Reglas observadas en el código heredado

    **Reservar**
    - Especialidad desconocida: 422, `Especialidad desconocida`.
    - Faltan paciente o teléfono: 422, `Faltan datos del paciente`.
    - Teléfono no válido: 422, `Teléfono no válido`.
    - Fecha inválida: 422, `Fecha no válida`.
    - Fecha pasada: 422, `No se puede reservar en el pasado`.
    - Fin de semana: 422, `La consulta no abre en fin de semana`.
    - Inicio fuera de intervalos de 15 minutos o con segundos: 422, `Las citas empiezan cada 15 minutos`.
    - Fuera del horario de 08:00 a 19:30: 422, `Fuera del horario de consulta`.
    - Sin profesionales libres: 409, `No hay profesionales libres`.

    **Cancelar**
    - Cita inexistente: 404, `La cita no existe`.
    - Cita ya cancelada: 409, `La cita ya estaba cancelada`.
    - Cita pasada: 409, `La cita ya ha pasado`.
    - Menos de 24 horas de antelación: 409, `Solo se puede cancelar con 24 horas de antelación`.

    ### Mapa de componentes
    - Navegador o curl → `main.py` / FastAPI → `ServicioCitas`.
    - `ServicioCitas` → PostgreSQL.
    - `ServicioCitas` → SMTP / Mailpit.
    - `ServicioCitas` → reloj del sistema.
    - Hay tres dependencias externas directas desde `ServicioCitas`, lo que dificulta probarlo de manera aislada.

    ### Línea base de SonarQube Cloud en main
    - Project key: `jcheca-main_reservasalud`.
    - Líneas de código: 622.
    - Deuda técnica: 89 minutos.
    - Ratio de deuda: 0,5 %; rating de mantenibilidad A.
    - Vulnerabilidades: 9.
    - Security hotspots: 0.
    - Duplicación: 0,0 %.
    - Incidencias de mantenibilidad en Overview: [añadir el número cuando lo consulte].

    ### Complejidad y Ruff
    - `ruff check src` encontró un B904 en `servicio_citas.py`, al convertir una fecha inválida.
    - El cálculo manual de `cancelar` fue P = 4 y V(G) = 5; coincide con Ruff.
    - Ruff informó: `crear_tablas` = 3, `reservar` = 13, `cancelar` = 5 e `historial` = 2.
    - La propuesta de umbral para código nuevo queda pendiente de confirmar.

    ### Historial y hotspots
    - `servicio_citas.py`: 10 cambios; suma de V(G) = 24; puntuación = 240.
    - `main.py`: 3 cambios; suma de V(G) = 5; puntuación = 15.
    - `servicio_citas.py` puntúa 16 veces más que `main.py`.
    - Marta Ruiz hizo 8 de los 10 cambios de `servicio_citas.py` (80 %); esto indica riesgo de concentración de conocimiento.
    - 4 de los 15 mensajes de commit originales siguen Conventional Commits.

    ### Deuda técnica
    - Cálculo: 89 / (30 × 622) × 100 = 0,477 %, que redondea a 0,5 %.
    - La calificación A indica una proporción baja de deuda estimada, pero no refleja por sí sola la complejidad, las dependencias externas ni la concentración de cambios.

    ### Vulnerabilidad SQL
    - La consulta normal del historial devolvió la cita del teléfono solicitado.
    - La consulta manipulada devolvió las citas de los tres teléfonos de prueba.
    - SonarQube Cloud detectó `SQL Injection via HTTP request in ServicioCitas.historial()` como Security/Blocker.
    - Abrí un borrador privado del aviso con severidad High; no lo publiqué. La propuesta de plazo es 7 días.
    - La corrección del SQL queda para la Parte E, después de escribir una prueba de regresión.

    ### Incidencias y resolución
    - Corregí un JSON inválido y utilicé los puertos definidos por `compose.yaml`: API 18000 y Mailpit 18025.
    - La guía muestra otros puertos; comprobé los puertos reales en la configuración del proyecto.

    ### Evidencias
    - E1, E2, E2b y E3 están fusionadas en `main`.
    - E4 y E5 están guardadas en la rama `docs/diagnostico-linea-base`, pendientes de commit y PR.

    ### Pendiente
    - Consultar el número de incidencias de mantenibilidad en Overview.
    - Confirmar el umbral propuesto para la complejidad del código nuevo.
    - Confirmar y fusionar el PR de diagnóstico.
    - Invitar al compañero revisor cuando tenga su usuario de GitHub.

    ### Diagnóstico de la Parte C
    - SonarQube Cloud, en `main`: 622 líneas, 89 minutos de deuda técnica, ratio 0,5 %, rating A, 9 vulnerabilidades, 0 security hotspots y 0 % de duplicación.
    - Incidencias de mantenibilidad mostradas en Overview: pendiente de consultar.
    - `ruff check src` encontró un B904 en `servicio_citas.py`.
    - Ruff C901: `crear_tablas` = 3, `reservar` = 13, `cancelar` = 5, `historial` = 2. Para `cancelar`, el cálculo manual fue P = 4 y V(G) = 5.
    - Hotspot: `servicio_citas.py`, 10 cambios × suma V(G) 24 = 240. `main.py`, 3 × 5 = 15. Marta Ruiz hizo 8 de los 10 cambios del servicio (80 %). Cuatro de los 15 commits originales siguen Conventional Commits.
    - Ratio de deuda: 89 / (30 × 622) × 100 = 0,477 %, que redondea a 0,5 %.
    - La prueba de SQL mostró que una consulta manipulada al historial devuelve las citas de los tres pacientes de prueba. SonarQube la marca Security/Blocker. Se creó un borrador privado del aviso con severidad High, sin publicarlo.
    - E4 y E5 están guardadas en esta rama; quedan pendientes de commit y PR.


## Sesión 2 (Partes D a F)

    ### Parte D: Plan de ACS y decisión arquitectónica
    - Preparé el Plan de ACS v0.1 en `docs/quality/PLAN-ACS.md`, con requisitos de calidad, marco normativo, estrategia de pruebas, gates y riesgos.
    - Documenté la propuesta de arquitectura hexagonal por etapas en `docs/adr/0001-arquitectura-hexagonal.md`. El ADR queda en estado `propuesta`.
    - Registré el trabajo en la incidencia #8. La Pull Request se fusionó en `main` y actualicé la rama local.

    ### Parte E: red de seguridad y corrección SQLi
    - Añadí pruebas para reservas (`test_reservar.py`, 12 casos), horario (`test_horario.py`, 12 casos) y cancelación e historial (`test_cancelar_historial.py`, 7 casos).
    - La suite de caracterización completa terminó con 33 casos pasados, por encima del mínimo de 25.
    - La prueba de 24 horas para cancelar no puede ser determinista mientras el servicio consulta `datetime.now()`. Se deja anotado para tratarlo al introducir un reloj inyectable en la Parte G.
    - La prueba de las 10:00 y 10:15 observó que el mismo profesional recibe ambas citas de cardiología, aunque se solapan. Abrí el Issue #12 y no corregí ese comportamiento.
    - La prueba contra SQLi falló antes de parametrizar la consulta. Después, el test de seguridad pasó con la consulta parametrizada; la suite completa también pasó.
    - E6: `docs/evidencias/lab2/E6_20261214T164418Z.txt` (33 casos pasados). E7b: `docs/evidencias/lab2/E7b_20261214T164720Z.txt` (prueba de seguridad pasada).
    - El fallo se observó antes de la corrección, pero no se guardó entonces con el script como E7a; queda pendiente esa evidencia.
    - Recuperé E7a ejecutando la prueba contra el commit vulnerable `f59f133` en una rama temporal; quedó registrada con código de salida 1. Se generó después de fusionar la PR #11, así que no forma parte de aquella PR original.
    - La corrección y su test se fusionaron juntos en la PR #11 antes de completar la suite, aunque la guía ordena separar esos cambios. Las pruebas restantes se guardaron en el commit `ab27510`, rama `test/caracterizacion-completa`.

    ### Parte F: revisión estructural y revisión con IA
    - Preparé `docs/revision-estructural.md` con ayuda de IA; esa ayuda está declarada en `docs/lab2-ia.md`. Por tanto, la revisión estructural no fue independiente.
    - Guardé la revisión completa de IA en `docs/evidencias/lab2/E8_revision-ia.md`.
    - Audité diez observaciones y las contrasté con el código, las pruebas y las evidencias. Clasifiqué como discutibles los riesgos de concurrencia y el impacto del patrón N+1, que no medimos ni reproducimos.
    - F.4 no se realizará por decisión del estudiante; queda fuera del trabajo entregado.



## Sesión 3 (Partes G y H)

    ### Parte G: refactorización hexagonal y pruebas unitarias
    - Añadí modelos y puertos de dominio, casos de uso para reservar, cancelar y consultar el historial, y adaptadores para SQL, SMTP y reloj.
    - Creé la raíz de composición de la API para poder inyectar dependencias reales o dobles de prueba y traducir errores del dominio a respuestas HTTP.
    - Retiré `servicio_citas.py` después de pasar las 33 pruebas de caracterización.
    - Añadí pruebas unitarias con repositorio en memoria, notificador espía y reloj fijo. Pasan 11 pruebas, incluidas las traducciones HTTP 404 y 422.
    - Medición E10a: en cinco ejecuciones, las 33 pruebas de caracterización promediaron 7,251 s (219,7 ms por prueba); las 11 unitarias promediaron 0,041 s (3,7 ms por prueba).
    - Medición E10b: con `docker ps` vacío, las 11 pruebas unitarias pasaron en 0,51 s.

    ### Parte H: arquitectura como prueba
    - Añadí tres contratos de import-linter en `pyproject.toml`: orden de capas, dominio sin frameworks ni infraestructura y casos de uso sin dependencias tecnológicas.
    - E11a demostró que los contratos detectan imports prohibidos directos y transitivos. También se rompe el contrato de aplicación porque `aplicacion.citas` importa `dominio.modelos`, que a su vez importa los módulos prohibidos.
    - Retiré los imports temporales y E11b confirmó `3 kept, 0 broken`.
    - Documenté en ADR-0002 la decisión de usar import-linter, las alternativas consideradas y el riesgo de excepciones injustificadas.

## Sesión 4 (Partes I y J)

    ### Parte I: gates G0, G1 y G2
    - Activé G0 con pre-commit. La primera ejecución corrigió formato y finales de línea; la segunda pasó todos los hooks, incluido import-linter.
    - Configuré Semgrep, el workflow de GitHub Actions y SonarQube Cloud. Guardé el token de Sonar como secreto `SONAR_TOKEN` del repositorio.
    - En la PR #23, Build, Semgrep, SonarQube y SonarCloud pasaron. Trivy bloqueó el cambio al detectar cuatro vulnerabilidades altas en `python-multipart==0.0.17`; guardé el resultado como E13a.
    - Comprobé que el código no usa `python-multipart` y que ningún paquete instalado depende de él. Lo eliminé de `requirements.in`, regeneré `requirements.txt` y desinstalé el paquete.
    - Después de retirarlo, la suite completa pasó: 44 pruebas en 3,52 s. Documenté la decisión en ADR-0003.
    - Tras eliminar la dependencia, los cinco checks de la PR #23 pasaron; guardé el resultado como E13b.
    - Añadí `.github/CODEOWNERS` con `@jcheca-main` como propietario. Por indicación del profesor, no activé aprobaciones obligatorias de un revisor; el ruleset mantiene la protección mediante PR.

    ### Parte I.6: pruebas de fuego
    - E12a: Gitleaks bloqueó el token falso generado para la prueba.
    - E12b: el primer intento fue detenido por Ruff antes de llegar a import-linter; en el segundo, import-linter bloqueó el import prohibido tanto en dominio como en aplicación por la dependencia transitiva.
    - E14a: Semgrep detectó `semgrep.sql-construida-con-cadenas`. Build también falló y Sonar se omitió en esta PR temporal; la cerré sin fusionarla.
    - El ruleset activo exige PR, rama actualizada y los cuatro checks de G1/G2. Por exención del profesor, las aprobaciones obligatorias siguen en 0; por tanto, no realicé E14b/E14c ni afirmo que se haya probado el bloqueo por falta de aprobación.
