from langgraph.graph import StateGraph, END
from app.graph.state import TicketState
from app.agents.supervisor import run_supervisor, route_next
from app.agents.triage_agent import run_triage_agent
from app.agents.knowledge_agent import run_knowledge_agent
from app.agents.support_agent import run_support_agent
import structlog

logger = structlog.get_logger()

_graph = None


def build_graph():
    """Build and compile the LangGraph agentic workflow."""
    workflow = StateGraph(TicketState)

    # Add nodes
    workflow.add_node("supervisor", run_supervisor)
    workflow.add_node("triage", run_triage_agent)
    workflow.add_node("knowledge_retrieval", run_knowledge_agent)
    workflow.add_node("support", run_support_agent)

    # Entry point
    workflow.set_entry_point("supervisor")

    # Conditional routing from supervisor
    workflow.add_conditional_edges(
        "supervisor",
        route_next,
        {
            "triage": "triage",
            "knowledge_retrieval": "knowledge_retrieval",
            "support": "support",
            "END": END,
        },
    )

    # All agents loop back to supervisor
    workflow.add_edge("triage", "supervisor")
    workflow.add_edge("knowledge_retrieval", "supervisor")
    workflow.add_edge("support", "supervisor")

    return workflow.compile()


def get_graph():
    global _graph
    if _graph is None:
        _graph = build_graph()
        logger.info("LangGraph workflow compiled")
    return _graph


async def run_agentic_workflow(ticket_data: dict) -> dict:
    """Execute the full agentic workflow for a ticket."""
    graph = get_graph()

    initial_state: TicketState = {
        "ticket_id": ticket_data["id"],
        "ticket_title": ticket_data["title"],
        "ticket_description": ticket_data["description"],
        "customer_name": ticket_data["customer_name"],
        "customer_email": ticket_data["customer_email"],
        # Defaults
        "category": "",
        "priority": "medium",
        "sentiment": "neutral",
        "triage_reasoning": "",
        "requires_escalation": False,
        "retrieved_docs": [],
        "knowledge_context": "",
        "draft_response": "",
        "response_confidence": 0.0,
        "suggested_actions": [],
        "messages": [],
        "next_agent": "",
        "iterations": 0,
        "final_response": "",
        "error": None,
        "agent_steps": [],
    }

    final_state = await graph.ainvoke(initial_state)
    logger.info("Workflow completed", ticket_id=ticket_data["id"], steps=len(final_state.get("agent_steps", [])))
    return final_state
