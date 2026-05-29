"""
tools/ticket_tools.py — LangChain-compatible tools that agents can call
to interact with the ticket system and knowledge base.
These are registered as structured tools and can be used with
tool-calling LLMs or bound to LangGraph nodes.
"""

from langchain_core.tools import tool
from app.rag.retriever import retrieve_knowledge
import structlog

logger = structlog.get_logger()


@tool
async def search_knowledge_base(query: str, k: int = 5) -> str:
    """
    Search the product knowledge base for relevant articles.
    Use this tool to find documentation, FAQs, or procedures
    relevant to a customer's issue before crafting a response.

    Args:
        query: The search query describing the customer's issue.
        k: Number of results to return (default 5).

    Returns:
        Formatted string of relevant knowledge base articles.
    """
    docs = await retrieve_knowledge(query, k=k)
    if not docs:
        return "No relevant knowledge base articles found."

    parts = []
    for i, doc in enumerate(docs, 1):
        title = doc["metadata"].get("title", f"Article {i}")
        score = doc["relevance_score"]
        parts.append(f"[{i}] {title} (relevance: {score:.2f})\n{doc['content']}")

    return "\n\n---\n\n".join(parts)


@tool
def classify_ticket_priority(
    description: str,
    category: str,
    sentiment: str,
) -> str:
    """
    Determine ticket priority based on description, category, and sentiment.

    Returns one of: critical, high, medium, low
    """
    description_lower = description.lower()

    # Critical signals
    critical_keywords = ["outage", "breach", "data loss", "cannot access", "system down", "urgent", "emergency"]
    if any(kw in description_lower for kw in critical_keywords):
        return "critical"

    # High signals
    high_keywords = ["payment", "charge", "billing error", "account locked", "cannot login", "broken", "not working"]
    if any(kw in description_lower for kw in high_keywords) or sentiment == "angry":
        return "high"

    # Sentiment-based
    if sentiment == "frustrated" or category in ("refund", "complaint"):
        return "medium"

    if category == "feature_request":
        return "low"

    return "medium"


@tool
def format_support_response(
    customer_name: str,
    issue_summary: str,
    solution_steps: list[str],
    closing: str = "Please don't hesitate to reach out if you need further assistance.",
) -> str:
    """
    Format a professional support response with consistent structure.

    Args:
        customer_name: First name of the customer.
        issue_summary: Brief acknowledgment of the issue.
        solution_steps: List of step-by-step instructions.
        closing: Closing sentence for the response.

    Returns:
        Formatted support response string.
    """
    steps_text = "\n".join(f"{i}. {step}" for i, step in enumerate(solution_steps, 1))
    return (
        f"Dear {customer_name},\n\n"
        f"Thank you for reaching out to us. {issue_summary}\n\n"
        f"Here are the steps to resolve your issue:\n\n"
        f"{steps_text}\n\n"
        f"{closing}\n\n"
        "Best regards,\nSupport Team"
    )
