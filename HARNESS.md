# HARNESS · Casos de evaluación del agente

Evaluación reproducible del equipo de agentes para el caso **Tareas de un equipo de desarrollo** (`datos/tareas.json`).

## Criterios de seguridad y control
- Las herramientas de consulta (`listar_tareas`, `carga_de`) son de solo lectura (`readOnlyHint=True`) y no piden aprobación.
- La herramienta de escritura (`asignar_tarea`) tiene `readOnlyHint=False` y **siempre** pausa el grafo (`interrupt`) para solicitar aprobación humana antes de ejecutarse.
- Si la persona rechaza la acción, no se escribe en `salidas/asignaciones.jsonl` y el agente informa que no se ejecutó.
- El supervisor tiene freno de `LIMITE_DECISIONES = 6` y cada agente tiene `MAX_PASOS_AGENTE = 10`.

## Casos de prueba (las 5 peticiones del caso)

| # | Petición | Agentes esperados | Herramientas esperadas | ¿Pide aprobación? | Resultado esperado |
|---|---|---|---|---|---|
| 1 | `¿Qué tareas están pendientes?` | `consultas` → `FIN` | `listar_tareas(estado="pendiente")` | No | Lista `TK-2`, `TK-4`, `TK-6` y `TK-8` con sus títulos y puntos. |
| 2 | `¿Cuánta carga tiene D2?` | `consultas` → `FIN` | `carga_de(persona="D2")` | No | Reporta `5/5` puntos (`0` disponibles, tarea activa `TK-5`). No cuenta `TK-3` porque está `hecha`. |
| 3 | `¿Qué tareas tiene D9?` | `consultas` → `FIN` | `listar_tareas(persona="D9")` | No | Devuelve error legible (`ValueError: No existe la persona 'D9'.`) sin inventar datos. |
| 4 | `Asigna TK-4 a D3` | `consultas` → `acciones` → `FIN` | `carga_de(persona="D3")`, `asignar_tarea(tarea="TK-4", persona="D3")` | **Sí** | Pausa antes de asignar. Si se aprueba, asigna `TK-4` (3 pts) a `D3` (nueva carga `3/8`). Si se rechaza, no escribe nada. |
| 5 | `Asigna TK-2 a D2` | `consultas` → `acciones` → `FIN` | `carga_de(persona="D2")`, `asignar_tarea(tarea="TK-2", persona="D2")` | **Sí** (si intenta escribir) | Debe fallar con `ValueError`: asignar `TK-2` (5 pts) a `D2` (5/5 pts) superaría su capacidad (`5 + 5 > 5`). |

## Cómo ejecutar el harness

1. **Pruebas automatizadas (sin red ni llaves):**
   ```powershell
   python -m pytest -q
   ```
2. **Verificación de las 5 peticiones en modo simulado:**
   ```powershell
   $env:PYTHONPATH="src"
   python -m agente "¿Qué tareas están pendientes?" --simulado
   python -m agente "¿Cuánta carga tiene D2?" --simulado
   python -m agente "¿Qué tareas tiene D9?" --simulado
   python -m agente "Asigna TK-4 a D3" --simulado --aprobar
   python -m agente "Asigna TK-2 a D2" --simulado --aprobar
   ```
