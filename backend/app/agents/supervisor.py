from app.core.config import settings
import structlog

logger = structlog.get_logger()

AGENT_SEQUENCE = ["triage", "knowledge_retrieval", "support", "END"]


async def run_supervisor(state: dict) -> dict:
    """Supervisor: decide which agent to run next based on state."""
    iterations = state.get("iterations", 0)
    agent_steps = state.get("agent_steps", [])
    completed_agents = {step["agent"] for step in agent_steps}

    # Safety limit
    if iterations >= settings.MAX_AGENT_ITERATIONS:
        logger.warning("Max iterations reached", ticket_id=state.get("ticket_id"))
        return {**state, "next_agent": "END", "iterations": iterations + 1}

    # Error check
    if state.get("error") and iterations > 2:
        return {**state, "next_agent": "END", "iterations": iterations + 1}

    # Determine next agent
    if "triage" not in completed_agents:
        next_agent = "triage"
    elif "knowledge_retrieval" not in completed_agents:
        next_agent = "knowledge_retrieval"
    elif "support" not in completed_agents:
        next_agent = "support"
    else:
        next_agent = "END"

    logger.info("Supervisor routing", next=next_agent, iteration=iterations)

    return {
        **state,
        "next_agent": next_agent,
        "iterations": iterations + 1,
    }


def route_next(state: dict) -> str:
    """LangGraph conditional edge: return the next node name."""
    return state.get("next_agent", "END")
