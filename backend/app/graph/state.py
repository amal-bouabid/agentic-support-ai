from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage
import operator


class TicketState(TypedDict):
    """Complete state for the ticket processing graph."""

    # Input
    ticket_id: int
    ticket_title: str
    ticket_description: str
    customer_name: str
    customer_email: str

    # Triage Agent output
    category: str
    priority: str
    sentiment: str
    triage_reasoning: str
    requires_escalation: bool

    # Knowledge Retrieval output
    retrieved_docs: list[dict]
    knowledge_context: str

    # Support Agent output
    draft_response: str
    response_confidence: float
    suggested_actions: list[str]

    # Supervisor
    messages: Annotated[Sequence[BaseMessage], operator.add]
    next_agent: str
    iterations: int
    final_response: str
    error: str | None

    # Trace
    agent_steps: list[dict]
