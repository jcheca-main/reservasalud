# Plan de ACS · ReservaSalud · v0.1

<!--
Estructura de las diapositivas 3.8.3 (contenido mínimo de cada sección) y 3.8.4
(extracto del plan v3.2 de ReservaSalud) del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-12 | E011 | Línea base, requisitos RC-1 a RC-5, gates G0-G6 y riesgos |

## 1. Propósito, alcance y contexto  ·  Lab 2
<!-- Producto, usuarios, características críticas ISO/IEC 25010 y requisitos de calidad medibles. -->

ReservaSalud es una plataforma SaaS de citas médicas para clínicas privadas. El alcance de este plan es `citas-api`, que expone la API FastAPI, guarda citas en PostgreSQL y envía avisos mediante la pasarela de correo/SMS. Sus usuarios son las clínicas y sus pacientes. Las características de calidad prioritarias son confidencialidad, fiabilidad y mantenibilidad, incluida la capacidad de probar las reglas de negocio.

| ID | Característica · subcaracterística | Requisito medible | Cómo se mide |
|---|---|---|---|
| RC-1 | Seguridad · confidencialidad | Cero vulnerabilidades altas o críticas fuera del plazo de corrección. | SonarQube Cloud, Semgrep y Trivy. |
| RC-2 | Mantenibilidad · modularidad | Cero contratos de arquitectura rotos en `main`. | `lint-imports` en G0/G1. |
| RC-3 | Mantenibilidad · testabilidad | El 100 % de las pruebas unitarias de dominio y aplicación pasan con Docker detenido. | `pytest -m "not caracterizacion"` con Docker apagado. |
| RC-4 | Mantenibilidad · analizabilidad | Las funciones nuevas tienen V(G) ≤ 5. | Ruff C901 en revisión y CI. |
| RC-5 | Fiabilidad · disponibilidad | Al menos el 99,5 % de las solicitudes válidas de reserva obtiene el resultado esperado, sin errores 5xx, en una ventana de 30 días. | SLI de `POST /citas`; se medirá en el Lab 5. |



## 2. Marco normativo  ·  Lab 2
<!-- RGPD (datos de salud), CRA o NIS2 (y por qué), ENS si aplica, AI Act para la IA de huecos. -->

RGPD
La API trata datos de pacientes y citas que pueden revelar información de salud, una categoría especial de datos personales. En pruebas, evidencias y prompts se usarán datos ficticios. El plan exige minimizar los datos almacenados, restringir el acceso y proteger la confidencialidad, integridad y disponibilidad. RGPD, arts. 9 y 32

NIS2
Se evalúa la posible aplicación de NIS2 porque ReservaSalud es un servicio SaaS para clínicas y la Directiva contempla proveedores de servicios cloud y entidades del sector salud. La aplicabilidad concreta depende del tipo y tamaño del operador; queda pendiente de validación jurídica y de comprobar la transposición española antes de afirmar que el servicio está sujeto a ella. Directiva NIS2, estado de aplicación en España.

ENS
No se presupone que el ENS aplique a este SaaS privado. Se revisará si el servicio se presta a una Administración pública o entra en el ámbito de un contrato público.

AI Act
La IA prevista solo sugerirá huecos de agenda; no hará diagnósticos ni decidirá tratamientos. La clasificación como riesgo mínimo es provisional y se revisará en el Lab 3 si cambia su finalidad. Si el sistema interactúa directamente con pacientes, se revisarán las obligaciones de transparencia aplicables desde el 2 de agosto de 2026. Comisión Europea: marco del AI Act, obligaciones de transparencia.



## 3. Organización y roles  ·  Lab 2
<!-- Quién decide qué: RACI mínimo, CODEOWNERS, revisor asignado. -->

| Actividad | Autor (E011) | Compañero revisor | Profesor (Tech Lead) |
|---|---|---|---|
| Código, pruebas y evidencias | R/A | C | I |
| Revisión y aprobación del PR | I | R/A | C |
| Plan ACS y decisiones de arquitectura | R | C | A |
| Release y entrega | R/A | C | I |

R = realiza la actividad; A = responde por la decisión o resultado; C = consultado; I = informado.

El usuario del compañero revisor está pendiente de asignación por el profesor. Cuando se asigne, se invitará al repositorio y se añadirá como propietario en CODEOWNERS durante la Parte I.


## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5
<!-- Se completa en el Lab 5. -->

## 5. Estándares y Definition of Done  ·  Lab 2
<!-- Estilo, revisión, documentación y criterios de aceptación de un PR. -->

- Los cambios se trabajan en una rama y se enlazan a un Issue.
- Los commits usan Conventional Commits.
- Todo cambio entra en `main` mediante un PR; no se permiten push directos.
- El PR incluye pruebas para el comportamiento modificado y mantiene las pruebas de caracterización en verde.
- Ruff y los controles de arquitectura están en verde.
- El PR tiene aprobación del revisor asignado y cumple los quality gates vigentes.
- Se actualizan el plan, la bitácora y las evidencias cuando el cambio los afecta.
- No se incluyen credenciales ni datos reales de pacientes; las pruebas usan datos ficticios.
- El uso de IA se declara en `docs/lab2-ia.md`, y el autor revisa y puede explicar los cambios.


## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3
<!-- Pirámide, tipos de prueba, cobertura, mutación, datos y entornos. -->

- Se seguirá una pirámide de pruebas: muchas pruebas unitarias rápidas, menos pruebas de integración y pocas pruebas de extremo a extremo.
- En el Lab 2 se añadirán pruebas de caracterización para fijar el comportamiento actual de reservar, cancelar e historial, incluyendo clases de equivalencia y valores límite.
- Tras la refactorización, las reglas de dominio y aplicación se probarán con dobles, sin depender de Docker.
- Las pruebas de integración cubrirán los adaptadores reales de PostgreSQL y Mailpit.
- Se usarán datos ficticios en las pruebas y evidencias.
- La cobertura y las pruebas adicionales se concretarán en el Lab 3, una vez exista una base suficiente para medirlas.


## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)
<!-- Para cada gate: criterio, umbral, acción (hard/soft), responsable y evidencia (diapositivas 3.4.2 y 3.4.3). -->

| Gate / estado | Criterio y umbral | Acción | Responsable | Evidencia |
|---|---|---|---|---|
| G0 · Implantado (Lab 2) | Antes de cada commit: Ruff sin errores, cero secretos y cero contratos de arquitectura rotos. | Bloquea el commit. | Autor y hooks locales. | `.pre-commit-config.yaml`; E12a y E12b. |
| G1 · Implantado (Lab 2) | En cada PR: build y pruebas pasan; Semgrep no encuentra SQL construido con cadenas; Trivy no informa vulnerabilidades altas o críticas abiertas. | Bloquea la fusión. | Autor y CI. | `.github/workflows/calidad.yml`; `.semgrep/reservasalud.yml`; E13a, E13b y E14a. |
| G2 · Implantado (Lab 2) | En código nuevo: Sonar Way pasa; cobertura ≥80 %, duplicación ≤3 % y hotspots nuevos revisados. | Bloquea la fusión. | Autor y CI. | Check de SonarQube Cloud; E13b. |
| G3 · Adaptado por exención del profesor (Lab 2) | Cada PR debe dirigirse a `main`, estar actualizado y pasar los cuatro checks obligatorios. `CODEOWNERS` asigna la propiedad; aprobaciones obligatorias: 0 por exención docente. | Bloquea la fusión si falta un check o la rama no está actualizada. | Autor y CI. | `.github/CODEOWNERS`; ruleset `main protegida`; PR #23. |
| G4 · Planificado (Lab 4; propuesta) | Se despliega solo una imagen firmada, con SBOM y cero vulnerabilidades críticas. | Bloquea el despliegue. | CI/CD y responsable de release. | Firma, SBOM, escaneo y despliegue GitOps. |
| G5 · Planificado (Lab 3; propuesta) | El 100 % de los criterios de aceptación nuevos tiene pruebas; objetivo provisional de mutación ≥70 %. | Bloquea la fusión de funciones nuevas. | Autor y CI. | Resultados de pruebas y reporte de mutación. |
| G6 · Planificado (Lab 5; propuesta) | El SLO de `POST /citas` cumple ≥99,5 % en la ventana acordada. | Pausa el despliegue si se incumple el SLO. | Tech Lead / responsable de fiabilidad. | Panel de SLI/SLO y reporte de despliegue. |


## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4
<!-- SAST, SCA, secretos y plazos de corrección por severidad. -->

- Las vulnerabilidades críticas se corrigen en un máximo de 48 horas desde su confirmación; las altas, en un máximo de 7 días.
- Las vulnerabilidades medias y bajas se triagean, asignan a una persona responsable y reciben un plazo documentado.
- Las vulnerabilidades sin corregir se gestionan mediante un borrador de security advisory privado; no se publican detalles explotables antes de la corrección.
- G0 busca secretos con Gitleaks; G1 ejecuta Semgrep y Trivy; G2 analiza el código nuevo con SonarQube Cloud.
- Dependabot mantiene la vigilancia de dependencias y propone actualizaciones de seguridad.
- Las dependencias se fijan en los archivos de requisitos; los tokens se guardan como secretos del repositorio y no en el código.
- Las pruebas, capturas, logs y prompts usan solo datos ficticios de pacientes.
- En el Lab 4 se ampliará la cadena de suministro con imágenes firmadas y SBOM.


## 9. Despliegue y gestión de cambios  ·  Lab 4

## 10. Observabilidad e incidentes  ·  Lab 5

## 11. Fiabilidad y resiliencia  ·  Lab 5

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5

| Métrica | Línea base `main` (2026-12-12) | `v1.0.0` |
|---|---:|---:|
| Líneas de código (SonarQube) | 622 | 412 |
| Rating de mantenibilidad | A | A |
| Incidencias de mantenibilidad | 10 | 1 |
| Deuda técnica | 89 min | 5 min |
| Ratio de deuda técnica | 0,5 % | 0,0 % |
| Vulnerabilidades | 9 | 1 |
| Security hotspots | 0 | 0 |
| Duplicación | 0,0 % | 0,0 % |
| V(G) de reservar | 13 | 3 (`ReservarCita.__call__`) |
| V(G) de cancelar | 5 | 2 (`CancelarCita.__call__`) |
| Puntuación hotspot de `servicio_citas.py` | 240 | No aplica: módulo retirado |
| Concentración de cambios en `servicio_citas.py` (Marta Ruiz) | 80 % | No aplica: módulo retirado |
| V(G) máxima con Ruff C901 | 13 | 8 (`validar_solicitud`) |
| Pruebas automatizadas | 1 | 44 (33 de caracterización y 11 unitarias) |
| Cobertura de pruebas (SonarQube) | — | 99,3 % |
## 13. Riesgos  ·  Lab 2
<!-- Riesgos de calidad identificados, probabilidad, impacto y mitigación. -->

| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| Inyección SQL en el historial permite consultar citas de otros pacientes; se reprodujo en local. | Alta | Crítico: exposición de información de citas médicas. | Corregir con consulta parametrizada en la Parte E, conservar una prueba de regresión y añadir una regla Semgrep. Gestionar el aviso en privado hasta corregir. |
| El conocimiento de `servicio_citas.py` está concentrado: Marta Ruiz realizó el 80 % de sus cambios. | Alta | Alto: una salida del equipo puede bloquear el mantenimiento. | Refactorizar por módulos, documentar decisiones en ADR y requerir revisión por PR. |
| Refactorizar sin una red suficiente de pruebas puede cambiar el comportamiento heredado. | Alta | Alto: reservas o cancelaciones podrían dejar de funcionar. | Añadir pruebas de caracterización antes de refactorizar y exigirlas en CI. |
| Las vulnerabilidades de dependencias pueden permanecer sin corregir. SonarQube mostró 9 vulnerabilidades en la línea base. | Media | Alto: componentes vulnerables pueden facilitar ataques. | Mantener versiones fijadas, revisar alertas de Dependabot y bloquear en CI vulnerabilidades altas o críticas. |


## 14. Mejora continua y revisión  ·  Lab 2
<!-- Frecuencia de revisión, quién aprueba y dónde queda el historial. -->

- El plan se revisa al inicio y al cierre de cada laboratorio, antes de cada release y después de un incidente o cambio importante de arquitectura.
- El autor propone y documenta cada cambio en un Pull Request; el compañero revisor lo revisa y el profesor, como Tech Lead, aprueba cambios en objetivos o gates.
- El historial oficial del plan se conserva en `docs/quality/PLAN-ACS.md` y en el historial de Git de los Pull Requests.
