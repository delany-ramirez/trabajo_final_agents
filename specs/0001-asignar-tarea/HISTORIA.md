# Historia 0001 · Asignar tarea pendiente respetando capacidad

**Como** líder técnica,
**quiero** asignar una tarea pendiente a una persona sin pasarme de su capacidad,
**para** repartir el trabajo del sprint de forma justa.

## Criterios de aceptación
1. **Asignación válida:** dada una tarea en estado `pendiente` sin asignar (ej. `TK-4`, 3 pts) y una persona con capacidad disponible suficiente (ej. `D3`, 0/8 pts), `asignar_tarea` requiere aprobación humana y, tras aprobarse, registra la asignación en `salidas/asignaciones.jsonl` y refleja la nueva carga (`3/8`).
2. **Aprobación rechazada:** si la persona rechaza la acción en la pausa (`interrupt`), la herramienta no se ejecuta y no se registra ninguna asignación.
3. **Capacidad superada:** si la suma de puntos activos (excluyendo tareas `hecha`) más los puntos de la nueva tarea supera `capacidad_puntos` (ej. `TK-2` de 5 pts para `D2` con 5/5 pts), se lanza `ValueError` indicando el exceso de capacidad.
4. **Tarea hecha o ya asignada:** si la tarea está `hecha` (ej. `TK-3`) o ya está asignada (ej. `TK-1`), se lanza `ValueError` explicando por qué no puede reasignarse.
5. **Identificadores inexistentes:** si la tarea o la persona no existen (ej. `D9`), se lanza `ValueError` con un mensaje claro.
