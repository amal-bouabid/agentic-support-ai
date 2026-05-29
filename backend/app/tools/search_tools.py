"""
tools/search_tools.py — Web-search and auxiliary search tools for agents.
These can be optionally enabled when agents need real-time information
beyond what's stored in the local knowledge base.
"""

from langchain_core.tools import tool
import structlog

logger = structlog.get_logger()


@tool
def get_ticket_categories() -> list[str]:
    """
    Return the list of valid ticket categories for classification.
    Use this when you need to select the most appropriate category
    for a customer issue.
    """
    return [
        "billing",
        "technical",
        "account",
        "shipping",
        "product",
        "refund",
        "complaint",
        "feature_request",
        "other",
    ]


@tool
def get_escalation_criteria() -> dict:
    """
    Return the criteria used to decide whether a ticket should be escalated
    to a human specialist or Tier-2 support.
    """
    return {
        "always_escalate": [
            "Security incidents or data breaches",
            "Legal threats or regulatory complaints (GDPR, etc.)",
            "Payment disputes exceeding $500",
            "Requests from VIP or Enterprise customers",
            "Media or press inquiries",
        ],
        "consider_escalating": [
            "Customer has contacted support 3+ times for the same issue",
            "Issue unresolved for more than 48 hours",
            "Technical bug requiring engineering involvement",
            "Sentiment marked as 'angry' with critical priority",
        ],
        "no_escalation": [
            "Standard FAQ questions",
            "Feature requests with clear documentation",
            "Basic account management tasks",
        ],
    }


@tool
def suggest_response_tone(sentiment: str, priority: str) -> str:
    """
    Suggest the appropriate tone for a support response based on
    customer sentiment and ticket priority.

    Args:
        sentiment: Customer sentiment (angry, frustrated, neutral, satisfied, confused)
        priority: Ticket priority (critical, high, medium, low)

    Returns:
        Tone guidance string for the support agent.
    """
    tone_map = {
        "angry": "Very empathetic and apologetic. Acknowledge their frustration explicitly. Avoid jargon. Be direct with a clear resolution path.",
        "frustrated": "Empathetic and solution-focused. Validate their experience. Provide clear steps.",
        "confused": "Patient and educational. Use simple language. Break down steps clearly. Offer additional resources.",
        "neutral": "Professional and efficient. Be helpful and concise.",
        "satisfied": "Warm and positive. Reinforce the solution. Encourage engagement.",
    }

    base_tone = tone_map.get(sentiment, "Professional and helpful.")

    if priority == "critical":
        return f"{base_tone} URGENT: Acknowledge the severity and provide immediate escalation path."
    elif priority == "high":
        return f"{base_tone} Treat with urgency and provide a timeline."

    return base_tone
