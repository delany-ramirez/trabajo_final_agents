"""Ejecutar el equipo desde la terminal.

    python -m agente "¿Qué tareas están pendientes?" --simulado
    python -m agente "Asigna TK-4 a D3" --simulado
    python -m agente "¿Cuánta carga tiene D2?"                              (con llave en .env)
    python -m agente "Asigna TK-4 a D3" --simulado --aprobar | --rechazar  (sin preguntar)
    python -m agente --dibujar                                             (el grafo en Mermaid)
"""
import sys

from langchain_core.messages import HumanMessage
from langgraph.types import Command

from .equipo import construir_equipo
from .modelo import modelo_para


def main(args: list[str]) -> int:
    flags = {a for a in args if a.startswith("--")}
    texto = " ".join(a for a in args if not a.startswith("--"))
    equipo = construir_equipo(modelo_para("--simulado" in flags or "--dibujar" in flags))
    if "--dibujar" in flags:
        print(equipo.get_graph().draw_mermaid())
        return 0
    if not texto:
        print(__doc__)
        return 1

    config = {"configurable": {"thread_id": "terminal"}, "recursion_limit": 40}
    entrada = {"messages": [HumanMessage(texto)], "decisiones": 0}
    while True:
        resultado = equipo.invoke(entrada, config)
        pausa = resultado.get("__interrupt__")
        if not pausa:
            break
        print("\n⏸  PAUSA · el agente quiere ejecutar:")
        for acc in pausa[0].value["acciones"]:
            print(f"     {acc['herramienta']}({acc['argumentos']})")
        if "--aprobar" in flags or "--rechazar" in flags:
            respuesta = "s" if "--aprobar" in flags else "n"
            print(f"   ¿Aprueba? (s/n): {respuesta}")
        else:
            respuesta = input("   ¿Aprueba? (s/n): ")
        entrada = Command(resume=respuesta.strip().lower().startswith("s"))

    print("\n" + "\n\n".join(m.content for m in resultado["messages"][1:]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
