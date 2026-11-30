import re

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from langsmith import traceable

from ...application.ports.assistant import Assistant
from ...application.ports.extract_invoice_data import ExtractInvoiceData
from ...application.ports.tool_gateway import ToolGateway
from ...domain.entities.confirmation import Confirmation
from ...domain.entities.reply import Reply
from .ocr_text import build_attachments_block
from .langgraph_tool_factory import LangGraphToolFactory

ALREADY_PROCESSED = "Esa acción ya se procesó."
PENDING_ACTION = "Tienes una acción pendiente de confirmar o cancelar."
THINK_BLOCK = re.compile(r"<think>.*?</think>", re.DOTALL)


class LangGraphAssistant(Assistant):
    def __init__(self, model, gateway: ToolGateway, system_prompt,
                 invoice_extractor: ExtractInvoiceData, checkpointer=None):
        self.model = model
        self.gateway = gateway
        self.invoice_extractor = invoice_extractor
        self.tool_factory = LangGraphToolFactory(gateway)
        self.system_prompt = system_prompt
        if checkpointer:
            self.checkpointer = checkpointer
        else:
            self.checkpointer = MemorySaver()

    @traceable(name="assistant.reply")
    def reply(self, thread_id, message, token, images=None):
        graph = self._build_graph(token)
        config = {"configurable": {"thread_id": thread_id}}
        if self._pending(graph, config):
            return Reply.message(PENDING_ACTION)
        graph.invoke({"messages": [self._human_message(message, images)]}, config)
        return self._to_reply(graph, config)

    # Reanuda la conversación cuando el usuario aprueba o rechaza una acción que quedó
    # pendiente de confirmación. Si ya no hay nada pendiente (o es otra confirmación),
    # avisa de que ya se procesó si no, continúa el grafo con la decisión.
    @traceable(name="assistant.resume")
    def resume(self, thread_id, decision, token):
        graph = self._build_graph(token)
        config = {"configurable": {"thread_id": thread_id}}
        pending = self._pending(graph, config)
        if not pending or pending.id != decision.interrupt_id:
            return Reply.message(ALREADY_PROCESSED)
        # Con varias confirmaciones pendientes a la vez (tool calls en paralelo),
        # LangGraph exige indicar a qué interrupción corresponde cada respuesta.
        resume = {pending.id: {"approved": decision.approved}}
        graph.invoke(Command(resume=resume), config)
        return self._to_reply(graph, config)

    def _build_graph(self, token):
        specs = self.gateway.list_tools(token)
        tools = self.tool_factory.build_all(specs, token)
        return create_agent(
            self.model,
            tools,
            system_prompt=self.system_prompt,
            checkpointer=self.checkpointer,
        )

    def _human_message(self, message, images):
        if not images:
            return HumanMessage(message)
        attachments = build_attachments_block(self.invoice_extractor, images)
        if message:
            return HumanMessage(message + "\n\n" + attachments)
        return HumanMessage(attachments)

    def _pending(self, graph, config):
        interrupts = graph.get_state(config).interrupts
        if interrupts:
            return interrupts[0]
        return None

    def _to_reply(self, graph, config):
        pending = self._pending(graph, config)
        last = graph.get_state(config).values["messages"][-1]
        text = THINK_BLOCK.sub("", last.text).strip()
        if pending:
            summary = pending.value["summary"]
            if text:
                summary = text
            confirmation = Confirmation(
                interrupt_id=pending.id,
                tool=pending.value["tool"],
                arguments=pending.value["arguments"],
                summary=summary,
            )
            return Reply.confirm(confirmation)
        return Reply.message(text)

