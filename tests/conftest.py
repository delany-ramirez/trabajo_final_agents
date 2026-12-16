"""Un LLM falso para probar el equipo sin red ni llave (como en los laboratorios 2 y 3)."""
import pytest
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.runnables import RunnableLambda

from agente import herramientas


class LLMFalso(BaseChatModel):
    """Responde con un guion. Como supervisor, devuelve las decisiones de `decisiones` en orden."""
    guion: list = []
    decisiones: list = []

    @property
    def _llm_type(self) -> str:
        return "falso"

    def bind_tools(self, tools, **kwargs):
        return self

    def with_structured_output(self, schema, **kwargs):
        return RunnableLambda(lambda _: schema(siguiente=self.decisiones.pop(0), motivo="guion"))

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        mensaje = self.guion.pop(0) if self.guion else AIMessage("fin del guion")
        return ChatResult(generations=[ChatGeneration(message=mensaje)])


def pide(nombre, args):
    return AIMessage(content="", tool_calls=[{"name": nombre, "args": args, "id": "c1", "type": "tool_call"}])


@pytest.fixture(autouse=True)
def salidas_temporales(tmp_path, monkeypatch):
    """Las herramientas de escritura escriben en una carpeta temporal, no en el proyecto."""
    monkeypatch.setattr(herramientas, "SALIDAS", tmp_path / "salidas")
    return tmp_path / "salidas"
