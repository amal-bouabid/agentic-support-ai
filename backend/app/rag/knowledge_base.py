import json
import os
from pathlib import Path
from langchain_core.documents import Document
from app.rag.retriever import get_vectorstore
import structlog

logger = structlog.get_logger()

KNOWLEDGE_BASE_PATH = Path(__file__).parent.parent.parent / "data" / "knowledge_base.json"


async def seed_knowledge_base(force: bool = False) -> int:
    """Seed ChromaDB with product knowledge base documents."""
    vectorstore = get_vectorstore()

    # Check if already seeded
    existing = vectorstore._collection.count()
    if existing > 0 and not force:
        logger.info("Knowledge base already seeded", docs=existing)
        return existing

    if not KNOWLEDGE_BASE_PATH.exists():
        logger.warning("Knowledge base file not found", path=str(KNOWLEDGE_BASE_PATH))
        return 0

    with open(KNOWLEDGE_BASE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    documents = []
    for item in data.get("documents", []):
        doc = Document(
            page_content=item["content"],
            metadata={
                "category": item.get("category", "general"),
                "title": item.get("title", ""),
                "source": item.get("source", "knowledge_base"),
                "tags": ",".join(item.get("tags", [])),
            },
        )
        documents.append(doc)

    if documents:
        vectorstore.add_documents(documents)
        logger.info("Knowledge base seeded", count=len(documents))

    return len(documents)
