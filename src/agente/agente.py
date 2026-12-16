"""UN AGENTE: el grafo de las sesiones 3 y 4 (modelo ⇄ herramientas, con aprobación humana).

    START → [modelo] ── no pide herramientas ────────────→ END
               ▲   ├── solo lectura ─────────────────────→ [herramientas] ─┐
               │   └── alguna de escritura ─→ [aprobar] ⏸                  │
               │                              sí ─→ [herramientas]         │
               │                              no ─→ [modelo]               │
               └───────────────────────────────────────────────────────────┘

Normalmente NO necesita cambiar este archivo.
"""
from __future__ import annotations

from typing import Literal

from langchain_core.messages import SystemMessage, ToolMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import Command, interrupt

RECHAZO = "La persona rechazó esta acción. No se ejecutó."


def es_solo_lectura(herramienta) -> bool:
    """Ante la duda, NO es de solo lectura: se pide aprobación."""
    return bool((herramienta.metadata or {}).get("readOnlyHint"))


def construir_agente(llm, herramientas: list, instrucciones: str):
    sensibles = {h.name for h in herramientas if not es_solo_lectura(h)}
    llm_con_herramientas = llm.bind_tools(herramientas)

    def modelo(estado: MessagesState) -> dict:
        return {"messages": [llm_con_herramientas.invoke([SystemMessage(instrucciones)] + estado["messages"])]}

    def decidir(estado: MessagesState) -> Literal["herramientas", "aprobar", "__end__"]:
        llamadas = estado["messages"][-1].tool_calls
        if not llamadas:
            return END
        return "aprobar" if any(t["name"] in sensibles for t in llamadas) else "herramientas"

    def aprobar(estado: MessagesState) -> Command[Literal["herramientas", "modelo"]]:
        llamadas = estado["messages"][-1].tool_calls
        aprobado = interrupt({"acciones": [{"herramienta": t["name"], "argumentos": t["args"]} for t in llamadas]})
        if aprobado:
            return Command(goto="herramientas")
        return Command(goto="modelo", update={"messages": [
            ToolMessage(RECHAZO, tool_call_id=t["id"], name=t["name"]) for t in llamadas]})

    grafo = StateGraph(MessagesState)
    grafo.add_node("modelo", modelo)
    grafo.add_node("aprobar", aprobar)
    grafo.add_node("herramientas", ToolNode(herramientas, handle_tool_errors=True))
    grafo.add_edge(START, "modelo")
    grafo.add_conditional_edges("modelo", decidir, ["herramientas", "aprobar", END])
    grafo.add_edge("herramientas", "modelo")
    # Sin checkpointer propio: usa el del equipo, y así la pausa (interrupt) llega hasta quien lo ejecuta.
    return grafo.compile()
