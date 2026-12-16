# Agente de Gestión de Tareas del Sprint

**Autor(a):** Delany Ramirez · **Caso:** Tareas de un equipo de desarrollo (`tareas-equipo`) · **Curso:** Fundamentos de agentes de IA y sistemas multiagente

## El caso

La líder técnica de un equipo de desarrollo ficticio necesita consultar rápidamente el estado de las tareas del sprint, verificar la carga de trabajo en puntos de cada integrante y asignar tareas pendientes sin sobrecargar a nadie. Este equipo de agentes consulta los datos de prueba en `datos/tareas.json`, calcula la carga activa (sin contar tareas ya terminadas) y asigna tareas pendientes solo después de solicitar aprobación humana.

## Cómo está hecho

Un equipo de agentes en LangGraph, a partir de la plantilla del curso (`proyecto-final/plantilla`):

```mermaid
graph TD
    START([inicio]) --> supervisor
    supervisor -. consultas .-> consultas[consultas<br/>solo lectura]
    supervisor -. acciones .-> acciones[acciones<br/>escritura con aprobación]
    supervisor -. FIN .-> END([fin])
    consultas --> supervisor
    acciones --> supervisor
```

| Agente | Herramientas | Tipo |
|---|---|---|
| `consultas` | `listar_tareas`, `carga_de` | lectura |
| `acciones` | `listar_tareas`, `carga_de`, `asignar_tarea` | lectura / escritura (con aprobación) |

La decisión de arquitectura está en [`ADR.md`](ADR.md); el harness de evaluación, en [`HARNESS.md`](HARNESS.md); la historia inicial, en [`specs/0001-asignar-tarea/HISTORIA.md`](specs/0001-asignar-tarea/HISTORIA.md).

## Cómo ejecutarlo

```bash
python -m venv .venv
# Windows: .\.venv\Scripts\Activate.ps1   ·   macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q                       # sin llave ni red
```

```bash
# macOS / Linux
PYTHONPATH=src python -m agente "Asigna TK-4 a D3" --simulado
```

```powershell
# PowerShell
$env:PYTHONPATH="src"; python -m agente "Asigna TK-4 a D3" --simulado
```

Con un modelo real: copie `.env.ejemplo` como `.env`, ponga su llave de Groq u OpenRouter (gratis) y quite `--simulado`.

## Ejemplo de ejecución

Consulta de solo lectura (`¿Cuánta carga tiene D2?`):

```text
$env:PYTHONPATH="src"; python -m agente "¿Cuánta carga tiene D2?" --simulado
[supervisor] → consultas  (primero, consultar el estado del sprint)
   [consultas] ACTUAR   carga_de({'persona': 'D2'})
   [consultas] OBSERVAR {"persona": "D2", "nombre": "Dev 2", "puntos_asignados": 5, "capacidad_puntos": 5, "puntos_disponibles": 0, "tareas_activas": ["TK-5"]}
[supervisor] → FIN  (ya está todo)

[consultas] Resultado: {"persona": "D2", "nombre": "Dev 2", "puntos_asignados": 5, "capacidad_puntos": 5, "puntos_disponibles": 0, "tareas_activas": ["TK-5"]}
```

Acción de escritura con pausa de aprobación humana (`Asigna TK-4 a D3`):

```text
$env:PYTHONPATH="src"; python -m agente "Asigna TK-4 a D3" --simulado
[supervisor] → consultas  (primero, consultar el estado del sprint)
   [consultas] ACTUAR   carga_de({'persona': 'D3'})
   [consultas] OBSERVAR {"persona": "D3", "nombre": "Dev 3", "puntos_asignados": 0, "capacidad_puntos": 8, "puntos_disponibles": 8, "tareas_activas": []}
[supervisor] → acciones  (piden asignar una tarea)

⏸  PAUSA · el agente quiere ejecutar:
     asignar_tarea({'tarea': 'TK-4', 'persona': 'D3'})
   ¿Aprueba? (s/n): s
   [acciones] ACTUAR   asignar_tarea({'tarea': 'TK-4', 'persona': 'D3'})
   [acciones] OBSERVAR Asignada TK-4 ('Pipeline de CI', 3 puntos) a D3. Carga actual: 3/8 puntos.
[supervisor] → FIN  (ya está todo)

[consultas] Resultado: {"persona": "D3", "nombre": "Dev 3", "puntos_asignados": 0, "capacidad_puntos": 8, "puntos_disponibles": 8, "tareas_activas": []}

[acciones] Resultado: Asignada TK-4 ('Pipeline de CI', 3 puntos) a D3. Carga actual: 3/8 puntos.
```
