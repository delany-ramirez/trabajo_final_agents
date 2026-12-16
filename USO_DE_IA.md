# Cómo usé agentes de código

## Tres prompts o comandos que me sirvieron
1. **Implementación guiada desde la plantilla y el caso (`README.md` + `casos/tareas-equipo/CASO.md`):** pedirle al agente que leyera la plantilla completa y el caso antes de escribir código permitió respetar la arquitectura del curso (`@lectura`/`@escritura`, `salidas/` temporal en pruebas, modo `--simulado`) sin tocar `agente.py`.
2. **Prueba con el modelo real en terminal (`python -m agente "Asigna TK-4 a D3" --rechazar`):** sirvió para validar el flujo completo con un LLM real (más allá del guion simulado) y descubrir errores de integración que las pruebas unitarias con LLM falso no muestran.
3. **Auditoría directa contra `TRABAJO_FINAL.md`:** pedirle al agente contrastar el repositorio contra la rúbrica oficial permitió detectar a tiempo los entregables faltantes (`SPEC.md`, `PLAN.md`, `USO_DE_IA.md` y commits atómicos por tarea).

## Un cambio que rechacé
Inicialmente se consideró modificar `datos/tareas.json` directamente al ejecutar `asignar_tarea` o lanzar `ValueError` cuando una persona válida (`D3`) no tenía tareas. Se descartó ambas ideas: en su lugar se mantuvo `datos/tareas.json` inmutable escribiendo únicamente en `salidas/asignaciones.jsonl` (aislado en pruebas con `tmp_path`) y devolviendo `{"total": 0, "tareas": []}` para personas válidas sin tareas asignadas.

## Un error del agente que detecté
Al probar `"Asigna TK-4 a D3"` con el modelo real aparecieron dos fallos:
1. `listar_tareas(persona="D3")` devolvía `[]` (lista vacía) y la API del modelo rechazó el `ToolMessage` con `HTTP 400` (`messages.3.content: minimum number of items is 1`). Se corrigió devolviendo siempre un diccionario `{"total": ..., "tareas": [...]}` y se agregó la regla en `AGENTS.md`: **las herramientas nunca devuelven una lista vacía cruda `[]`**.
2. El agente `consultas` respondía que no podía asignar tareas en lugar de consultar el estado y la carga, provocando un bucle del supervisor hasta el límite de decisiones. Se corrigió aclarando en `instrucciones/consultas.md` y `instrucciones/supervisor.md` cómo colaborar en peticiones de asignación.

## Hoja de ruta de adopción (5 a 10 líneas)
Para adoptar agentes de código y agentes producto en un equipo real, empezaría por un flujo interno de bajo riesgo (consultas de solo lectura sobre tableros de tareas o incidencias con datos de prueba) acompañado de un archivo `AGENTS.md` claro y una suite de pruebas automatizadas sin red. Luego añadiría acciones de escritura acotadas con separación estricta de roles (`consultas` vs. `acciones`), pausa obligatoria de aprobación humana (`interrupt`), límites de pasos/decisiones y validación de errores en código antes de tocar estado. Todas las llaves permanecerían fuera del repositorio (`.env` ignorado) y cada cambio generado por IA pasaría por revisión de `diff`, `SPEC` y pruebas en verde. Todavía **no** automatizaría despliegues a producción, cambios irreversibles en bases de datos ni decisiones con datos personales o sensibles sin supervisión humana directa.
