"""EL EQUIPO: un supervisor que coordina las consultas y asignaciones de tareas del sprint.

                 ┌──────────► consultas ──┐   (solo herramientas de lectura)
    START → supervisor                     │
                 ▲   └──────► acciones ───┤   (puede asignar tareas: pide aprobación)
                 └────────────────────────┘
                 └── FIN ──► END
"""
from __future__ import annotations

from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from pydantic import BaseModel, Field

from .agente import construir_agente
from .herramientas import HERRAMIENTAS_POR_AGENTE

INSTRUCCIONES = Path(__file__).resolve().parents[2] / "instrucciones"
LIMITE_DECISIONES = 6     # freno: el supervisor no puede decidir más de esto
MAX_PASOS_AGENTE = 10     # freno: pasos de cada agente por turno

# Los agentes del equipo y lo que el supervisor sabe de cada uno.
AGENTES = {
    "consultas": "Consulta las tareas del sprint (por estado o persona) y la carga de puntos de cada persona. Solo lectura.",
    "acciones": "Asigna tareas pendientes a personas del equipo validando estado y capacidad. Pide aprobación humana.",
}


class Equipo(MessagesState):
    siguiente: str
    decisiones: int


class Decision(BaseModel):
    """La decisión del supervisor."""
    siguiente: str = Field(description="El nombre de UN agente de la lista, o FIN")
    motivo: str = Field(description="Por qué, en una frase")


def leer(nombre: str) -> str:
    return (INSTRUCCIONES / f"{nombre}.md").read_text(encoding="utf-8")


def tablero(estado: Equipo) -> list:
    """Lo que ve cada agente: la petición y lo que ya hizo el equipo, en un solo mensaje."""
    texto = f"Petición: {estado['messages'][0].content}"
    hecho = [m.content for m in estado["messages"][1:]]
    if hecho:
        texto += "\n\nTrabajo del equipo hasta ahora:\n" + "\n\n".join(hecho)
    return [HumanMessage(texto)]


def construir_equipo(llm_para, checkpointer=None):
    """llm_para(rol) devuelve el modelo de cada rol: "supervisor" o el nombre de un agente."""
    agentes = {n: construir_agente(llm_para(n), HERRAMIENTAS_POR_AGENTE[n], leer(n)) for n in AGENTES}
    opciones = list(AGENTES) + ["FIN"]
    decisor = llm_para("supervisor").with_structured_output(Decision, method="function_calling")
    instrucciones = leer("supervisor") + "\n\nAgentes disponibles:\n" + "\n".join(f"- {n}: {d}" for n, d in AGENTES.items())

    def supervisor(estado: Equipo) -> dict:
        if estado.get("decisiones", 0) >= LIMITE_DECISIONES:
            return {"siguiente": "FIN", "messages": [AIMessage("[supervisor] Llegué al límite de decisiones.")]}
        d = decisor.invoke([SystemMessage(instrucciones)] + tablero(estado))
        if d.siguiente not in opciones:  # el modelo solo puede elegir entre opciones permitidas
            return {"siguiente": "FIN", "messages": [AIMessage(f"[supervisor] Opción no permitida: {d.siguiente}.")]}
        print(f"[supervisor] → {d.siguiente}  ({d.motivo})")
        return {"siguiente": d.siguiente, "decisiones": estado.get("decisiones", 0) + 1}

    def como_nodo(nombre: str):
        def nodo(estado: Equipo) -> dict:
            r = agentes[nombre].invoke({"messages": tablero(estado)}, {"recursion_limit": MAX_PASOS_AGENTE})
            for m in r["messages"][1:-1]:
                for t in getattr(m, "tool_calls", None) or []:
                    print(f"   [{nombre}] ACTUAR   {t['name']}({t['args']})")
                if isinstance(m, ToolMessage):
                    print(f"   [{nombre}] OBSERVAR {m.content}")
            return {"messages": [AIMessage(f"[{nombre}] {r['messages'][-1].content}")]}
        return nodo

    def despues_del_supervisor(estado: Equipo) -> str:
        return END if estado["siguiente"] == "FIN" else estado["siguiente"]

    grafo = StateGraph(Equipo)
    grafo.add_node("supervisor", supervisor)
    for n in AGENTES:
        grafo.add_node(n, como_nodo(n))
        grafo.add_edge(n, "supervisor")
    grafo.add_edge(START, "supervisor")
    grafo.add_conditional_edges("supervisor", despues_del_supervisor, list(AGENTES) + [END])
    return grafo.compile(checkpointer=checkpointer or InMemorySaver())
