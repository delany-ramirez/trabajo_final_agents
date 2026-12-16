# SPEC · 0001 · Consultar y asignar tareas del sprint

## Objetivo
Permitir que la líder técnica consulte el estado de las tareas del sprint, revise la carga activa de cada persona y asigne tareas pendientes sin superar su capacidad en puntos, exigiendo aprobación humana antes de cualquier escritura.

## Fuente de datos y persistencia
- **Lectura base:** `datos/tareas.json` (datos ficticios, nunca se sobrescribe).
  - `personas`: lista con `id`, `nombre`, `capacidad_puntos`.
  - `tareas`: lista con `id`, `titulo`, `puntos`, `estado` (`pendiente`, `en_progreso`, `hecha`), `asignada_a`, `etiquetas`.
- **Escritura:** cada asignación aprobada se agrega como línea JSON en `salidas/asignaciones.jsonl` (`{"tarea": ..., "persona": ..., "puntos": ...}`).
- Al cargar datos (`_cargar()`), las asignaciones registradas en `salidas/asignaciones.jsonl` se superponen en memoria marcando `asignada_a` y `estado = "en_progreso"`.

## Contratos de herramientas

### 1. `listar_tareas(estado: str | None = None, persona: str | None = None) -> dict` (`@lectura`)
- **Comportamiento:** filtra tareas por `estado` y/o `persona`. Normaliza mayúsculas/minúsculas y espacios.
- **Retorno:** `{"total": int, "tareas": list[dict]}` (devuelve siempre un diccionario para evitar listas vacías crudas en `ToolMessage`).
- **Errores (`ValueError`):**
  - `estado` fuera de `{"pendiente", "en_progreso", "hecha"}`.
  - `persona` inexistente en `datos/tareas.json` (p. ej. `D9`).

### 2. `carga_de(persona: str) -> dict` (`@lectura`)
- **Comportamiento:** suma los puntos de las tareas asignadas a `persona` cuyo estado sea distinto de `hecha`.
- **Retorno:** `{"persona", "nombre", "puntos_asignados", "capacidad_puntos", "puntos_disponibles", "tareas_activas"}`.
- **Errores (`ValueError`):** `persona` inexistente.
- **Caso borde:** `D2` tiene `TK-3` (`hecha`, 2 pts) y `TK-5` (`en_progreso`, 5 pts) con capacidad 5 → `puntos_asignados = 5`, `puntos_disponibles = 0`, `tareas_activas = ["TK-5"]`.

### 3. `asignar_tarea(tarea: str, persona: str) -> str` (`@escritura`)
- **Aprobación:** marcada con `@escritura` (`readOnlyHint=False`); el grafo pausa (`interrupt`) antes de ejecutarla.
- **Validaciones (`ValueError`):**
  - Tarea inexistente.
  - Persona inexistente.
  - Tarea en estado `hecha` (p. ej. `TK-3`).
  - Tarea ya asignada o en estado distinto de `pendiente` (p. ej. `TK-1`).
  - `carga_actual + tarea.puntos > persona.capacidad_puntos` (p. ej. `TK-2` de 5 pts para `D2` con 5/5 pts).
- **Efecto:** escribe en `salidas/asignaciones.jsonl` y devuelve confirmación con la nueva carga (`nueva_carga/capacidad`).

## Arquitectura del equipo
- **Supervisor** (`equipo.py`): decide entre `consultas`, `acciones` o `FIN`, con frenos `LIMITE_DECISIONES = 6` y `MAX_PASOS_AGENTE = 10`.
- **`consultas`**: `[listar_tareas, carga_de]` (solo lectura).
- **`acciones`**: `[listar_tareas, carga_de, asignar_tarea]` (lectura + escritura con aprobación).

## Preguntas abiertas
Ninguna. Todas las reglas de negocio, formatos de salida, casos borde y manejo de errores están cerrados y cubiertos por pruebas automatizadas.
