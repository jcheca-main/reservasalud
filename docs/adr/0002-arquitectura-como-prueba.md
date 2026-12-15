# ADR-0002: Verificar la arquitectura con contratos ejecutables

- **Estado:** aceptada
- **Fecha:** 2026-12-15
- **Decisores:** responsable de arquitectura y responsable técnico

    ## Contexto

    La ADR-0001 establece que el dominio debe mantenerse independiente de frameworks e infraestructura, y que las dependencias deben apuntar hacia el dominio. Una revisión manual puede pasar por alto dependencias indirectas. Necesitamos una comprobación automática que detecte esas infracciones antes de fusionar cambios.

    En la Parte H configuramos tres contratos con import-linter: el orden entre capas, las dependencias prohibidas del dominio y las dependencias prohibidas de los casos de uso. `include_external_packages = true` permite comprobar también dependencias de terceros y de la biblioteca estándar.

    Las evidencias E11a y E11b muestran el control fallando ante imports prohibidos y pasando después de retirarlos.

    ## Opciones consideradas

    1. **Revisión manual de imports:** no requiere herramientas adicionales, pero depende de que quien revisa detecte también las dependencias transitivas.
    2. **Prueba propia con el módulo `ast`:** permite definir reglas a medida, pero obliga a mantener código de análisis y no ofrece directamente el análisis de contratos transitivos usado aquí.
    3. **import-linter:** comprueba contratos declarados sobre el grafo de imports y detecta dependencias directas e indirectas.

    ## Decisión

    Usaremos import-linter para comprobar los tres contratos definidos en `pyproject.toml`. Ejecutaremos `lint-imports` como verificación del cumplimiento de la arquitectura.

    ## Consecuencias

    - **Positivas:** las reglas quedan versionadas y se pueden ejecutar repetidamente; el análisis detecta imports prohibidos directos y transitivos. E11a demostró que falla ante infracciones y E11b que los tres contratos pasan al retirarlas.
    - **Negativas:** el equipo debe mantener la configuración y tener en cuenta las limitaciones del análisis estático, por ejemplo, imports construidos dinámicamente.
    - **Cómo sabremos si nos equivocamos:** si una dependencia prohibida llega a una capa que no debe conocerla sin que `lint-imports` falle, revisaremos los contratos y la herramienta. Toda excepción deberá justificarse y documentarse en una ADR; no añadiremos exclusiones sin explicar su motivo.
