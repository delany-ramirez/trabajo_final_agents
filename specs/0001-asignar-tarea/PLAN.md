# PLAN · 0001 · Consultar y asignar tareas del sprint

Cada tarea corresponde a un commit atómico en el repositorio.

1. **Tarea 1 · Base del proyecto y datos del caso:** incorporar la plantilla del curso (`pyproject.toml`, `requirements.txt`, `.gitignore`, `.env.ejemplo`, `agente.py`, `conftest.py`, `test_equipo.py`) junto con `CASO.md` y `datos/tareas.json`.
2. **Tarea 2 · Especificación de la historia 0001:** documentar `HISTORIA.md`, `SPEC.md` (sin preguntas abiertas) y `PLAN.md` en `specs/0001-asignar-tarea/`.
3. **Tarea 3 · Herramientas de lectura y escritura con pruebas:** implementar `listar_tareas`, `carga_de` y `asignar_tarea` en `src/agente/herramientas.py` y sus pruebas unitarias (incluidos casos borde y errores) en `tests/test_herramientas.py`.
4. **Tarea 4 · Equipo, instrucciones y modo simulado:** adaptar `src/agente/equipo.py`, `src/agente/modelo.py`, `src/agente/__main__.py` y los archivos de `instrucciones/` (`supervisor.md`, `consultas.md`, `acciones.md`) al dominio del sprint.
5. **Tarea 5 · Documentación final del trabajo:** completar `README.md`, `ADR.md`, `HARNESS.md`, `AGENTS.md` y `USO_DE_IA.md` y verificar `python -m pytest -q` en verde.
