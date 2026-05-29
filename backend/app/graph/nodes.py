"""
graph/nodes.py — Thin wrappers that adapt agent functions to LangGraph node signatures.
Each node receives the full TicketState and must return a (partial) state dict.
"""

from app.graph.state import TicketState
from app.agents.triage_agent import run_triage_agent
from app.agents.knowledge_agent import run_knowledge_agent
from app.agents.support_agent import run_support_agent
from app.agents.supervisor import run_supervisor


async def supervisor_node(state: TicketState) -> dict:
    return await run_supervisor(state)


async def triage_node(state: TicketState) -> dict:
    return await run_triage_agent(state)


async def knowledge_node(state: TicketState) -> dict:
    return await run_knowledge_agent(state)


async def support_node(state: TicketState) -> dict:
    return await run_support_agent(state)
