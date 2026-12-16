# Caso · Tareas de un equipo de desarrollo

**Quién lo usa:** La líder técnica de un equipo de desarrollo ficticio.
**Qué hace el agente:** Consulta las tareas del sprint y asigna tareas a las personas del equipo (con aprobación).

## Los datos
Están en `datos/tareas.json`. Son **inventados**: puede cambiarlos o agregar registros.

`personas` (id y capacidad en puntos del sprint) y `tareas` (id, título, puntos, estado: `pendiente`, `en_progreso` o `hecha`, a quién está asignada, etiquetas).

**Casos borde que ya traen** (úselos en sus pruebas): D2 tiene 5 puntos en progreso y capacidad 5 (las tareas hechas no cuentan); TK-3 está hecha y no se puede reasignar.

## Herramientas sugeridas
Necesita **dos** (tres en pareja), al menos **una de escritura**. Puede cambiarlas.

| Herramienta | Tipo | Qué hace | Errores que debe manejar (`ValueError`) |
|---|---|---|---|
| `listar_tareas(estado=None, persona=None)` | lectura | Tareas filtradas por estado o persona | Estado o persona que no existen |
| `carga_de(persona)` | lectura | Puntos asignados a una persona (sin contar las hechas) frente a su capacidad | Persona que no existe |
| `asignar_tarea(tarea, persona)` | escritura | Asigna una tarea pendiente a una persona | Tarea ya hecha o asignada; la persona superaría su capacidad |

## Agentes sugeridos
- `consultas`: las herramientas de lectura.
- `acciones`: la de escritura (pide aprobación) y, si la necesita, alguna de lectura.

## Peticiones para probar su agente
1. ¿Qué tareas están pendientes?
2. ¿Cuánta carga tiene D2?
3. ¿Qué tareas tiene D9?
4. Asigna TK-4 a D3
5. Asigna TK-2 a D2 (debe fallar: superaría su capacidad)

Úselas en el ejemplo de ejecución del README y como los cinco casos de su `HARNESS.md`.

## Una historia para empezar (`specs/0001-.../HISTORIA.md`)
**Como** líder técnica, **quiero** asignar una tarea pendiente a una persona sin pasarme de su capacidad, **para** repartir el trabajo del sprint de forma justa.
