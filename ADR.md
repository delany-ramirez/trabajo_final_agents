# ADR 001 · Arquitectura del equipo de agentes

**Contexto:** La líder técnica necesita consultar el estado de las tareas del sprint, revisar la carga de puntos de cada persona y asignar tareas pendientes sin superar la capacidad del equipo. Hacerlo con un solo agente mezcla consultas de solo lectura con acciones que modifican asignaciones y dificultan separar responsabilidades, permisos y aprobación humana.

**Opciones:** router (decide una vez) · supervisor (decide después de cada resultado) · jerárquica (equipos con coordinador)

**Decisión:** Arquitectura **supervisor** con dos agentes especializados: `consultas` (solo lectura: `listar_tareas`, `carga_de`) y `acciones` (escritura con aprobación humana: `asignar_tarea`, además de `listar_tareas` y `carga_de` para verificar datos). El supervisor evalúa el estado después de cada turno y decide si delegar a `consultas`, pasar a `acciones` o terminar (`FIN`).

**Consecuencias:** Se gana separación clara entre lectura y escritura, control estricto con pausa de aprobación humana (`interrupt`) antes de asignar tareas, y frenos explícitos (`LIMITE_DECISIONES`, `MAX_PASOS_AGENTE`). A cambio, requiere más llamadas al modelo (un turno del supervisor por cada delegación), lo cual es asumible dado el bajo volumen de turnos de una petición de sprint.
