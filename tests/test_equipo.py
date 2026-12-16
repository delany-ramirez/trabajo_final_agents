"""Pruebas del equipo con un LLM falso y herramientas falsas: el supervisor, la aprobación y los frenos.

No dependen de su caso: usan herramientas de prueba (una de lectura y una de escritura) en lugar de las suyas,
y los nombres de agentes que estén en equipo.AGENTES. Normalmente NO necesita cambiar este archivo.
"""
import pytest
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.tools import tool
from langgraph.types import Command

from agente import equipo as eq
from conftest import LLMFalso, pide

CONFIG = {"configurable": {"thread_id": "prueba"}, "recursion_limit": 40}
EFECTOS: list = []  # lo que la herramienta de escritura hizo "en el mundo"


@tool
def consultar(tema: str) -> str:
    """Consulta de prueba (lectura)."""
    return f"dato sobre {tema}"


@tool
def guardar(texto: str) -> str:
    """Acción de prueba (escritura)."""
    EFECTOS.append(texto)
    return "guardado"


consultar.metadata = {"readOnlyHint": True}
guardar.metadata = {"readOnlyHint": False}
PRIMERO, ULTIMO = list(eq.AGENTES)[0], list(eq.AGENTES)[-1]  # p. ej. consultas y acciones


@pytest.fixture(autouse=True)
def herramientas_de_prueba(monkeypatch):
    """Cada agente recibe consultar; el último también recibe guardar."""
    EFECTOS.clear()
    monkeypatch.setattr(eq, "HERRAMIENTAS_POR_AGENTE",
                        {n: [consultar, guardar] if n == ULTIMO else [consultar] for n in eq.AGENTES})


def armar(supervisor, guiones):
    """supervisor: decisiones en orden · guiones: {agente: [mensajes que responde, en orden]}"""
    modelos = {"supervisor": LLMFalso(decisiones=list(supervisor))}
    modelos.update({n: LLMFalso(guion=list(g)) for n, g in guiones.items()})
    return eq.construir_equipo(lambda rol: modelos.get(rol, LLMFalso()))


def correr(equipo, texto="petición"):
    return equipo.invoke({"messages": [HumanMessage(texto)], "decisiones": 0}, CONFIG)


def test_el_grafo_tiene_supervisor_y_agentes():
    assert {"supervisor", *eq.AGENTES} <= set(armar([], {}).get_graph().nodes)


def test_el_supervisor_delega_y_termina():
    r = correr(armar([PRIMERO, "FIN"], {PRIMERO: [pide("consultar", {"tema": "x"}), AIMessage("listo")]}))
    assert [m.content for m in r["messages"][1:]] == [f"[{PRIMERO}] listo"]


def test_la_escritura_pausa_antes_de_ejecutar():
    r = correr(armar([ULTIMO, "FIN"], {ULTIMO: [pide("guardar", {"texto": "a"}), AIMessage("ok")]}))
    assert r["__interrupt__"][0].value["acciones"] == [{"herramienta": "guardar", "argumentos": {"texto": "a"}}]
    assert EFECTOS == []


def test_aprobar_ejecuta():
    e = armar([ULTIMO, "FIN"], {ULTIMO: [pide("guardar", {"texto": "a"}), AIMessage("hecho")]})
    correr(e)
    r = e.invoke(Command(resume=True), CONFIG)
    assert r["messages"][-1].content == f"[{ULTIMO}] hecho" and EFECTOS == ["a"]


def test_rechazar_no_ejecuta():
    e = armar([ULTIMO, "FIN"], {ULTIMO: [pide("guardar", {"texto": "a"}), AIMessage("no lo hice")]})
    correr(e)
    r = e.invoke(Command(resume=False), CONFIG)
    assert r["messages"][-1].content == f"[{ULTIMO}] no lo hice" and EFECTOS == []


def test_una_opcion_no_permitida_termina():
    assert "Opción no permitida" in correr(armar(["inventado"], {}))["messages"][-1].content


def test_el_limite_de_decisiones_detiene_al_supervisor():
    vueltas = [PRIMERO] * eq.LIMITE_DECISIONES
    r = correr(armar(vueltas, {PRIMERO: [AIMessage(f"vuelta {i}") for i in range(eq.LIMITE_DECISIONES)]}))
    assert "límite de decisiones" in r["messages"][-1].content


def test_cada_agente_tiene_instrucciones():
    for nombre in ["supervisor", *eq.AGENTES]:
        assert eq.leer(nombre).strip(), f"Falta instrucciones/{nombre}.md"


def test_cada_agente_tiene_herramientas_reales():
    from agente.herramientas import HERRAMIENTAS_POR_AGENTE
    assert set(HERRAMIENTAS_POR_AGENTE) == set(eq.AGENTES), "AGENTES y HERRAMIENTAS_POR_AGENTE deben tener los mismos nombres"
