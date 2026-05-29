from app.rag.retriever import retrieve_knowledge
import structlog

logger = structlog.get_logger()


async def run_knowledge_agent(state: dict) -> dict:
    """Knowledge Retrieval Agent: fetch relevant docs from ChromaDB via RAG."""
    logger.info("Knowledge agent started", ticket_id=state.get("ticket_id"))

    try:
        # Build a rich query combining title, description, and category
        query = f"{state['ticket_title']} {state['ticket_description']}"
        if category := state.get("category"):
            query = f"[{category}] {query}"

        docs = await retrieve_knowledge(query)

        # Build context string
        if docs:
            context_parts = []
            for i, doc in enumerate(docs, 1):
                context_parts.append(
                    f"[KB-{i}] {doc['metadata'].get('title', 'Knowledge Article')}\n"
                    f"{doc['content']}\n"
                    f"(Relevance: {doc['relevance_score']})"
                )
            knowledge_context = "\n\n---\n\n".join(context_parts)
        else:
            knowledge_context = "No specific knowledge base articles found for this topic."

        step = {
            "agent": "knowledge_retrieval",
            "status": "success",
            "output": {
                "docs_retrieved": len(docs),
                "top_sources": [d["metadata"].get("title", "") for d in docs[:3]],
            },
        }

        logger.info("Knowledge agent completed", docs_found=len(docs))

        return {
            **state,
            "retrieved_docs": docs,
            "knowledge_context": knowledge_context,
            "agent_steps": state.get("agent_steps", []) + [step],
        }

    except Exception as e:
        logger.error("Knowledge agent failed", error=str(e))
        step = {"agent": "knowledge_retrieval", "status": "error", "error": str(e)}
        return {
            **state,
            "retrieved_docs": [],
            "knowledge_context": "Knowledge retrieval unavailable.",
            "agent_steps": state.get("agent_steps", []) + [step],
        }
