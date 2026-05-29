from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
import structlog

logger = structlog.get_logger()

SUPPORT_PROMPT = """You are a professional, empathetic customer support specialist for a tech company. 
Generate a helpful, clear, and personalized support response.

## Ticket Information
- **Title**: {title}
- **Description**: {description}
- **Customer**: {customer_name}
- **Category**: {category}
- **Priority**: {priority}
- **Sentiment**: {sentiment}

## Relevant Knowledge Base Articles
{knowledge_context}

## Instructions
1. Address the customer by name
2. Acknowledge their issue with empathy (especially if frustrated/angry)
3. Provide a clear, step-by-step solution based on the knowledge base
4. If escalation is needed, explain next steps
5. End with an offer to help further
6. Keep tone professional but warm
7. Response length: 150-300 words

Generate ONLY the response text, no JSON, no headers."""

CONFIDENCE_PROMPT = """Rate the confidence of this support response on a scale 0.0-1.0.
Consider: relevance, completeness, accuracy based on knowledge base.

Ticket: {title}
Response: {response}

Return ONLY a number between 0.0 and 1.0"""


def get_support_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
        api_key=settings.OPENAI_API_KEY,
        max_tokens=settings.LLM_MAX_TOKENS,
    )


async def run_support_agent(state: dict) -> dict:
    """Support Agent: generate a high-quality response using RAG context."""
    logger.info("Support agent started", ticket_id=state.get("ticket_id"))

    try:
        llm = get_support_llm()
        prompt = ChatPromptTemplate.from_template(SUPPORT_PROMPT)
        chain = prompt | llm

        result = await chain.ainvoke({
            "title": state["ticket_title"],
            "description": state["ticket_description"],
            "customer_name": state["customer_name"],
            "category": state.get("category", "general"),
            "priority": state.get("priority", "medium"),
            "sentiment": state.get("sentiment", "neutral"),
            "knowledge_context": state.get("knowledge_context", "No context available."),
        })

        draft_response = result.content.strip()

        # Estimate confidence based on knowledge docs
        docs = state.get("retrieved_docs", [])
        if docs:
            avg_score = sum(d.get("relevance_score", 0) for d in docs) / len(docs)
            confidence = min(0.95, max(0.4, avg_score + 0.2))
        else:
            confidence = 0.5

        # Extract suggested actions
        suggested_actions = []
        if state.get("requires_escalation"):
            suggested_actions.append("escalate_to_tier2")
        if state.get("priority") in ("critical", "high"):
            suggested_actions.append("send_priority_notification")
        suggested_actions.append("send_response_to_customer")

        step = {
            "agent": "support",
            "status": "success",
            "output": {
                "response_length": len(draft_response),
                "confidence": confidence,
                "suggested_actions": suggested_actions,
            },
        }

        logger.info("Support agent completed", confidence=confidence)

        return {
            **state,
            "draft_response": draft_response,
            "response_confidence": confidence,
            "suggested_actions": suggested_actions,
            "final_response": draft_response,
            "agent_steps": state.get("agent_steps", []) + [step],
        }

    except Exception as e:
        logger.error("Support agent failed", error=str(e))
        fallback = (
            f"Dear {state.get('customer_name', 'Customer')},\n\n"
            "Thank you for contacting our support team. We have received your request "
            "and a specialist will review it shortly. We apologize for any inconvenience.\n\n"
            "Best regards,\nSupport Team"
        )
        step = {"agent": "support", "status": "error", "error": str(e)}
        return {
            **state,
            "draft_response": fallback,
            "response_confidence": 0.3,
            "suggested_actions": ["manual_review_required"],
            "final_response": fallback,
            "agent_steps": state.get("agent_steps", []) + [step],
            "error": str(e),
        }
