from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from app.core.config import settings
import structlog

logger = structlog.get_logger()

TRIAGE_PROMPT = """You are an expert customer support triage agent. Analyze the support ticket and classify it precisely.

Ticket Title: {title}
Ticket Description: {description}
Customer: {customer_name}

Analyze and return JSON with this EXACT structure:
{{
  "category": "one of: billing, technical, account, shipping, product, refund, complaint, feature_request, other",
  "priority": "one of: critical, high, medium, low",
  "sentiment": "one of: frustrated, neutral, satisfied, angry, confused",
  "triage_reasoning": "2-3 sentences explaining your classification",
  "requires_escalation": false,
  "escalation_reason": null
}}

Priority guidelines:
- critical: service outage, security breach, data loss
- high: broken feature affecting work, payment issues
- medium: functionality degraded, billing question
- low: feature request, general inquiry

Return ONLY valid JSON, no markdown."""


class TriageOutput(BaseModel):
    category: str = Field(default="other")
    priority: str = Field(default="medium")
    sentiment: str = Field(default="neutral")
    triage_reasoning: str = Field(default="")
    requires_escalation: bool = Field(default=False)
    escalation_reason: str | None = Field(default=None)


def get_triage_llm() -> ChatOpenAI:
    if settings.USE_OLLAMA:
        from langchain_community.llms import Ollama
        return Ollama(base_url=settings.OLLAMA_BASE_URL, model=settings.OLLAMA_MODEL)
    return ChatOpenAI(
        model=settings.LLM_MODEL,
        temperature=0.0,
        api_key=settings.OPENAI_API_KEY,
    )


async def run_triage_agent(state: dict) -> dict:
    """Triage agent: classify ticket category, priority, and sentiment."""
    logger.info("Triage agent started", ticket_id=state.get("ticket_id"))

    try:
        llm = get_triage_llm()
        prompt = ChatPromptTemplate.from_template(TRIAGE_PROMPT)
        parser = JsonOutputParser(pydantic_object=TriageOutput)
        chain = prompt | llm | parser

        result = await chain.ainvoke({
            "title": state["ticket_title"],
            "description": state["ticket_description"],
            "customer_name": state["customer_name"],
        })

        step = {
            "agent": "triage",
            "status": "success",
            "output": {
                "category": result.get("category", "other"),
                "priority": result.get("priority", "medium"),
                "sentiment": result.get("sentiment", "neutral"),
            },
        }

        logger.info("Triage agent completed", category=result.get("category"), priority=result.get("priority"))

        return {
            **state,
            "category": result.get("category", "other"),
            "priority": result.get("priority", "medium"),
            "sentiment": result.get("sentiment", "neutral"),
            "triage_reasoning": result.get("triage_reasoning", ""),
            "requires_escalation": result.get("requires_escalation", False),
            "agent_steps": state.get("agent_steps", []) + [step],
        }

    except Exception as e:
        logger.error("Triage agent failed", error=str(e))
        step = {"agent": "triage", "status": "error", "error": str(e)}
        return {
            **state,
            "category": "other",
            "priority": "medium",
            "sentiment": "neutral",
            "triage_reasoning": "Triage failed, using defaults",
            "requires_escalation": False,
            "agent_steps": state.get("agent_steps", []) + [step],
            "error": str(e),
        }
