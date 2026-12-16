"""Pruebas unitarias de las herramientas del caso tareas-equipo (sin red ni llaves)."""
import json

import pytest

from agente.agente import es_solo_lectura
from agente.herramientas import asignar_tarea, carga_de, listar_tareas


# ───────────────────────────── listar_tareas ─────────────────────────────

def test_listar_todas_las_tareas():
    res = listar_tareas.invoke({})
    assert res["total"] == 8 and len(res["tareas"]) == 8


def test_listar_tareas_pendientes():
    ids = [t["id"] for t in listar_tareas.invoke({"estado": "pendiente"})["tareas"]]
    assert ids == ["TK-2", "TK-4", "TK-6", "TK-8"]


def test_listar_tareas_por_persona():
    ids = [t["id"] for t in listar_tareas.invoke({"persona": "D2"})["tareas"]]
    assert ids == ["TK-3", "TK-5"]


def test_listar_tareas_por_estado_y_persona():
    ids = [t["id"] for t in listar_tareas.invoke({"estado": "en_progreso", "persona": "D1"})["tareas"]]
    assert ids == ["TK-1", "TK-7"]


def test_listar_tareas_persona_sin_tareas_devuelve_dict_vacio():
    res = listar_tareas.invoke({"persona": "D3"})
    assert res == {"total": 0, "tareas": []}


@pytest.mark.parametrize(
    "args, error",
    [
        ({"estado": "cancelada"}, "Estado inválido"),
        ({"persona": "D9"}, "No existe la persona"),
    ],
)
def test_listar_tareas_rechaza_filtros_invalidos(args, error):
    with pytest.raises(ValueError, match=error):
        listar_tareas.invoke(args)


# ──────────────────────────────── carga_de ────────────────────────────────

def test_carga_de_d2_no_cuenta_tareas_hechas():
    """Caso borde del caso: D2 tiene TK-3 (2 pts, hecha) y TK-5 (5 pts, en_progreso), capacidad 5."""
    res = carga_de.invoke({"persona": "D2"})
    assert res["puntos_asignados"] == 5
    assert res["capacidad_puntos"] == 5
    assert res["puntos_disponibles"] == 0
    assert res["tareas_activas"] == ["TK-5"]


def test_carga_de_d1_y_d3():
    d1 = carga_de.invoke({"persona": "D1"})
    assert d1["puntos_asignados"] == 5 and d1["capacidad_puntos"] == 8 and d1["puntos_disponibles"] == 3
    d3 = carga_de.invoke({"persona": "D3"})
    assert d3["puntos_asignados"] == 0 and d3["capacidad_puntos"] == 8 and d3["puntos_disponibles"] == 8


def test_carga_de_persona_inexistente_falla():
    with pytest.raises(ValueError, match="No existe la persona"):
        carga_de.invoke({"persona": "D9"})


# ───────────────────────────── asignar_tarea ─────────────────────────────

def test_asignar_tarea_pendiente_escribe_y_actualiza_carga(salidas_temporales):
    msg = asignar_tarea.invoke({"tarea": "TK-4", "persona": "D3"})
    assert "TK-4" in msg and "D3" in msg and "3/8" in msg

    archivo = salidas_temporales / "asignaciones.jsonl"
    registros = [json.loads(l) for l in archivo.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert registros == [{"tarea": "TK-4", "persona": "D3", "puntos": 3}]

    # La carga y la lista reflejan la asignación registrada
    assert carga_de.invoke({"persona": "D3"})["puntos_asignados"] == 3
    assert [t["id"] for t in listar_tareas.invoke({"persona": "D3"})["tareas"]] == ["TK-4"]


def test_asignar_tarea_ya_asignada_en_sesion_falla(salidas_temporales):
    asignar_tarea.invoke({"tarea": "TK-4", "persona": "D3"})
    with pytest.raises(ValueError, match="ya está asignada"):
        asignar_tarea.invoke({"tarea": "TK-4", "persona": "D1"})


@pytest.mark.parametrize(
    "tarea, persona, error",
    [
        ("TK-99", "D3", "No existe la tarea"),
        ("TK-4", "D9", "No existe la persona"),
        ("TK-3", "D3", "ya está hecha"),
        ("TK-1", "D3", "ya está asignada"),
        ("TK-2", "D2", "superaría su capacidad"),
    ],
)
def test_asignar_tarea_rechaza_casos_invalidos(tarea, persona, error):
    with pytest.raises(ValueError, match=error):
        asignar_tarea.invoke({"tarea": tarea, "persona": persona})


# ───────────────────────── permisos de herramientas ──────────────────────

def test_cada_herramienta_declara_si_es_de_lectura():
    assert es_solo_lectura(listar_tareas)
    assert es_solo_lectura(carga_de)
    assert not es_solo_lectura(asignar_tarea)
