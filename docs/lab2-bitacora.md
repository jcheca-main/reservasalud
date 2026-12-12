# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

    ### Qué hice
    - Comprobé el entorno y publiqué el repositorio `jcheca-main/reservasalud`.
    - Protegí `main`, activé Dependabot y las opciones de seguridad.
    - Arranqué PostgreSQL, Mailpit y la API.

    ### Qué medí y probé
    - Versiones: Python 3.12.3, Git 2.43.0, Docker 29.8.1, Compose 5.5.1 y Make 4.3.
    - E1 registra las versiones; E2 demuestra que GitHub bloquea un push directo a `main`; E2b registra el ruleset activo.
    - Reservé citas de cardiología y dermatología: la API respondió 201, el historial mostró las citas y Mailpit capturó los avisos.
    - Probé tres errores: especialidad desconocida, teléfono inválido y fecha pasada. Cada solicitud respondió 422.

    ### Mapa de componentes
    Navegador o curl → `main.py` / FastAPI → `ServicioCitas`
    `ServicioCitas` → PostgreSQL
    `ServicioCitas` → SMTP / Mailpit
    `ServicioCitas` → reloj del sistema

    ### Incidencias y resolución
    - Corregí un JSON inválido y usé los puertos configurados en el proyecto: API 18000 y Mailpit 18025.
    
    ### Reglas del código heredado

        **Reservar**
        - Especialidad desconocida: 422, «Especialidad desconocida».
        - Faltan paciente o teléfono: 422, «Faltan datos del paciente».
        - Teléfono no válido: 422, «Teléfono no válido».
        - Fecha no válida: 422, «Fecha no válida».
        - Fecha en el pasado: 422, «No se puede reservar en el pasado».
        - Fin de semana: 422, «La consulta no abre en fin de semana».
        - Inicio fuera de intervalos de 15 minutos o con segundos: 422, «Las citas empiezan cada 15 minutos».
        - Fuera del horario: 422, «Fuera del horario de consulta».
        - Sin profesionales libres: 409, «No hay profesionales libres».

        **Cancelar**
        - Cita inexistente: 404, «La cita no existe».
        - Cita ya cancelada: 409, «La cita ya estaba cancelada».
        - Cita pasada: 409, «La cita ya ha pasado».
        - Menos de 24 horas de antelación: 409, «Solo se puede cancelar con 24 horas de antelación».


## Sesión 2 (Partes D a F)

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
