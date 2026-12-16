"""Herramientas del equipo de agentes para gestionar tareas de un sprint.

Caso: tareas-equipo (datos/tareas.json).
  - listar_tareas  → LECTURA   (consulta tareas por estado y/o persona)
  - carga_de       → LECTURA   (consulta puntos activos frente a la capacidad de una persona)
  - asignar_tarea  → ESCRITURA (asigna una tarea pendiente: pide aprobación humana)
"""
from __future__ import annotations

import json
from pathlib import Path

from langchain_core.tools import tool

RAIZ = Path(__file__).resolve().parents[2]
DATOS = RAIZ / "datos" / "tareas.json"
SALIDAS = RAIZ / "salidas"  # lo que escriben las herramientas de escritura (está en .gitignore)
ESTADOS_VALIDOS = ("pendiente", "en_progreso", "hecha")


def lectura(funcion):
    """Convierte la función en herramienta de SOLO LECTURA (no pide aprobación)."""
    h = tool(funcion)
    h.metadata = {"readOnlyHint": True}
    return h


def escritura(funcion):
    """Convierte la función en herramienta de ESCRITURA (pide aprobación humana)."""
    h = tool(funcion)
    h.metadata = {"readOnlyHint": False}
    return h


def _cargar() -> dict:
    """Carga los datos base y superpone las asignaciones registradas en salidas/asignaciones.jsonl."""
    datos = json.loads(DATOS.read_text(encoding="utf-8"))
    archivo = SALIDAS / "asignaciones.jsonl"
    if archivo.exists():
        tareas_por_id = {t["id"]: t for t in datos["tareas"]}
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if not linea:
                continue
            reg = json.loads(linea)
            tarea = tareas_por_id.get(reg["tarea"])
            if tarea is not None:
                tarea["asignada_a"] = reg["persona"]
                tarea["estado"] = "en_progreso"
    return datos


def _buscar_persona(datos: dict, persona: str) -> dict:
    pid = persona.strip().upper()
    encontrada = next((p for p in datos["personas"] if p["id"].upper() == pid), None)
    if encontrada is None:
        raise ValueError(f"No existe la persona '{persona}'.")
    return encontrada


def _carga_actual(datos: dict, persona_id: str) -> tuple[int, list[dict]]:
    activas = [
        t for t in datos["tareas"]
        if t["asignada_a"] == persona_id and t["estado"] != "hecha"
    ]
    return sum(t["puntos"] for t in activas), activas


# ───────────────────────────── Herramientas de lectura ─────────────────────────────

@lectura
def listar_tareas(estado: str | None = None, persona: str | None = None) -> dict:
    """Lista las tareas del sprint filtradas opcionalmente por estado ('pendiente', 'en_progreso', 'hecha')
    y/o por identificador de persona (por ejemplo, 'D1', 'D2', 'D3')."""
    datos = _cargar()
    estado_norm = None
    if estado is not None:
        estado_norm = estado.strip().lower()
        if estado_norm not in ESTADOS_VALIDOS:
            validos = ", ".join(ESTADOS_VALIDOS)
            raise ValueError(f"Estado inválido '{estado}'. Los estados válidos son: {validos}.")

    persona_id = None
    if persona is not None:
        persona_id = _buscar_persona(datos, persona)["id"]

    resultado = datos["tareas"]
    if estado_norm is not None:
        resultado = [t for t in resultado if t["estado"] == estado_norm]
    if persona_id is not None:
        resultado = [t for t in resultado if t["asignada_a"] == persona_id]
    return {"total": len(resultado), "tareas": resultado}


@lectura
def carga_de(persona: str) -> dict:
    """Devuelve los puntos asignados actualmente a una persona (sin contar tareas hechas)
    frente a su capacidad en el sprint, junto con los puntos disponibles y sus tareas activas."""
    datos = _cargar()
    p = _buscar_persona(datos, persona)
    puntos, activas = _carga_actual(datos, p["id"])
    capacidad = p["capacidad_puntos"]
    return {
        "persona": p["id"],
        "nombre": p["nombre"],
        "puntos_asignados": puntos,
        "capacidad_puntos": capacidad,
        "puntos_disponibles": capacidad - puntos,
        "tareas_activas": [t["id"] for t in activas],
    }


# ──────────────────────────── Herramientas de escritura ────────────────────────────

@escritura
def asignar_tarea(tarea: str, persona: str) -> str:
    """Asigna una tarea pendiente (por ejemplo, 'TK-4') a una persona del equipo (por ejemplo, 'D3').
    Verifica que la tarea no esté hecha ni asignada y que la persona no supere su capacidad."""
    datos = _cargar()
    tid = tarea.strip().upper()
    t = next((x for x in datos["tareas"] if x["id"].upper() == tid), None)
    if t is None:
        raise ValueError(f"No existe la tarea '{tarea}'. Use listar_tareas para ver las tareas disponibles.")

    p = _buscar_persona(datos, persona)

    if t["estado"] == "hecha":
        raise ValueError(f"La tarea {t['id']} ('{t['titulo']}') ya está hecha y no se puede reasignar.")
    if t["asignada_a"] is not None or t["estado"] != "pendiente":
        raise ValueError(
            f"La tarea {t['id']} ('{t['titulo']}') ya está asignada a {t['asignada_a']} (estado: {t['estado']})."
        )

    carga, _ = _carga_actual(datos, p["id"])
    capacidad = p["capacidad_puntos"]
    if carga + t["puntos"] > capacidad:
        raise ValueError(
            f"Asignar {t['id']} ({t['puntos']} puntos) a {p['id']} superaría su capacidad "
            f"({carga} + {t['puntos']} > {capacidad} puntos)."
        )

    SALIDAS.mkdir(exist_ok=True)
    archivo = SALIDAS / "asignaciones.jsonl"
    registro = {"tarea": t["id"], "persona": p["id"], "puntos": t["puntos"]}
    with archivo.open("a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")

    nueva_carga = carga + t["puntos"]
    return (
        f"Asignada {t['id']} ('{t['titulo']}', {t['puntos']} puntos) a {p['id']}. "
        f"Carga actual: {nueva_carga}/{capacidad} puntos."
    )


# Qué herramientas tiene cada agente del equipo (equipo.py).
HERRAMIENTAS_POR_AGENTE = {
    "consultas": [listar_tareas, carga_de],
    "acciones": [listar_tareas, carga_de, asignar_tarea],
}
