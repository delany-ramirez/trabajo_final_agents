# AGENTS.md

## Qué es este proyecto
Un equipo de agentes en LangGraph (supervisor + agentes `consultas` y `acciones`) para apoyar a la líder técnica en la consulta y asignación de tareas de un sprint (`tareas-equipo`). Solo usa datos de prueba en `datos/tareas.json`.

## Estructura
- `src/agente/herramientas.py` — herramientas del caso (`listar_tareas`, `carga_de`, `asignar_tarea`) y asignación en `HERRAMIENTAS_POR_AGENTE`.
- `src/agente/agente.py` — grafo de un agente (modelo ⇄ herramientas con pausa de aprobación humana en herramientas de escritura). Normalmente no se toca.
- `src/agente/equipo.py` — supervisor, listado `AGENTES` y frenos (`LIMITE_DECISIONES`, `MAX_PASOS_AGENTE`).
- `src/agente/modelo.py` — proveedor real (Groq / OpenRouter) o modelo simulado (`GUION_SIMULADO` y `PALABRAS_DE_ACCION`).
- `instrucciones/` — instrucciones del supervisor y de cada agente (`supervisor.md`, `consultas.md`, `acciones.md`).
- `datos/tareas.json` — datos ficticios de personas y tareas del sprint.
- `specs/` — historias de usuario y especificaciones.
- `tests/` — pruebas unitarias y de equipo sin red ni llaves.

## Comandos
- Todas las pruebas: `python -m pytest -q`
- Demo sin llave (PowerShell): `$env:PYTHONPATH="src"; python -m agente "Asigna TK-4 a D3" --simulado`
- Demo sin llave (macOS/Linux): `PYTHONPATH=src python -m agente "Asigna TK-4 a D3" --simulado`
- Diagrama Mermaid del grafo: `$env:PYTHONPATH="src"; python -m agente --dibujar`

## Reglas
- Cada herramienta lleva `@lectura` o `@escritura` y sus pruebas, incluidos los casos de error.
- Los errores de negocio lanzan `ValueError` con un mensaje claro para que el modelo pueda leerlo y explicar el motivo.
- Las herramientas nunca devuelven una lista vacía cruda (`[]`); usan un diccionario estructurado (por ejemplo `{"total": 0, "tareas": []}`) para evitar errores de `ToolMessage` en APIs compatibles con OpenAI.
- Las tareas `hecha` nunca cuentan para la carga activa de una persona ni se pueden reasignar.
- Las escrituras se registran en `salidas/asignaciones.jsonl` sin modificar `datos/tareas.json`.
- Para corregir un error: primero una prueba que falle.
- Las pruebas nunca usan red ni llaves.

## Lo que NO se hace
- No leer, mostrar ni modificar `.env`.
- No usar datos reales de personas ni de la institución.
- No desactivar ni debilitar pruebas para que pasen.
- No hacer `git push` sin que se pida.
