import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from app.core.config import settings
import structlog

logger = structlog.get_logger()

_chroma_client: chromadb.PersistentClient | None = None
_vectorstore: Chroma | None = None
_embeddings: HuggingFaceEmbeddings | None = None


def get_embeddings() -> HuggingFaceEmbeddings:
    global _embeddings
    if _embeddings is None:
        logger.info("Loading embedding model", model=settings.EMBEDDING_MODEL)
        _embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _embeddings


def get_vectorstore() -> Chroma:
    global _vectorstore
    if _vectorstore is None:
        embeddings = get_embeddings()
        _vectorstore = Chroma(
            collection_name=settings.CHROMA_COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=settings.CHROMA_PERSIST_DIR,
        )
        logger.info("ChromaDB vectorstore initialized", dir=settings.CHROMA_PERSIST_DIR)
    return _vectorstore


async def retrieve_knowledge(query: str, k: int | None = None) -> list[dict]:
    """Retrieve relevant knowledge base documents for a query."""
    k = k or settings.RAG_TOP_K
    vectorstore = get_vectorstore()

    try:
        docs_with_scores = vectorstore.similarity_search_with_score(query, k=k)
        results = []
        for doc, score in docs_with_scores:
            if score <= (1 - settings.RAG_SCORE_THRESHOLD):  # Chroma uses distance
                results.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                    "relevance_score": round(1 - score, 3),
                })
        logger.debug("RAG retrieval", query=query[:50], docs_found=len(results))
        return results
    except Exception as e:
        logger.error("RAG retrieval failed", error=str(e))
        return []
