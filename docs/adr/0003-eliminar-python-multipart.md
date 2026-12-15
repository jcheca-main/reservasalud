# ADR-0003: Eliminar la dependencia python-multipart

    - **Estado:** aceptada
    - **Fecha:** 2026-12-15
    - **Decisores:** responsable técnico y responsable de seguridad

    ## Contexto

    Trivy detectó cuatro vulnerabilidades altas en `python-multipart==0.0.17`, incluida CVE-2024-53981. La dependencia se añadió para una función aplazada de subida de justificantes médicos. La búsqueda en `src/` no encontró usos de `multipart`, `Form` ni `UploadFile`; `pip show` tampoco indicó paquetes dependientes.

    Tras eliminarla de `requirements.in` y regenerar `requirements.txt`, la suite completa pasó: 44 pruebas.

    ## Opciones consideradas

    1. **Actualizar `python-multipart`:** reduciría el riesgo conocido, pero mantendría una dependencia que el servicio no usa.
    2. **Eliminar la dependencia:** quitaría la superficie de ataque sin cambiar el comportamiento actual del servicio.
    3. **Mantener la versión y aceptar el riesgo:** conservaría una dependencia innecesaria y las vulnerabilidades detectadas.

    ## Decisión

    Eliminamos `python-multipart` de `requirements.in` y regeneramos `requirements.txt` con `pip-compile --strip-extras`. No se añade código de sustitución porque no existe ningún uso actual que sustituir.

    ## Consecuencias

    - **Positivas:** desaparece una dependencia no utilizada con vulnerabilidades altas; Trivy podrá confirmar el resultado en el pipeline; las 44 pruebas siguen pasando.
    - **Negativas:** si en el futuro se implementan formularios o carga de archivos, habrá que añadir una dependencia de multipart y evaluar su versión y riesgo antes de usarla.
    - **Cómo sabremos si nos equivocamos:** si una funcionalidad existente necesita formularios o carga de archivos, las pruebas o el uso del servicio lo revelarán. Al incorporar esa funcionalidad, se verificará que no haya vulnerabilidades altas o críticas sin corregir en la dependencia.
