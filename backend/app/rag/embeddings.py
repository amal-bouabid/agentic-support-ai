"""
rag/embeddings.py — Singleton embedding model with lazy loading.
Uses sentence-transformers locally (no API cost).
"""

from __future__ import annotations
from functools import lru_cache
from langchain_community.embeddings import HuggingFaceEmbeddings
from app.core.config import settings
import structlog

logger = structlog.get_logger()


@lru_cache(maxsize=1)
def get_embedding_model() -> HuggingFaceEmbeddings:
    """Return cached HuggingFace embedding model instance."""
    logger.info("Initializing embedding model", model=settings.EMBEDDING_MODEL)
    model = HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={
            "normalize_embeddings": True,
            "batch_size": 32,
        },
    )
    logger.info("Embedding model ready", model=settings.EMBEDDING_MODEL)
    return model


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a list of texts and return their vector representations."""
    model = get_embedding_model()
    return model.embed_documents(texts)


def embed_query(query: str) -> list[float]:
    """Embed a single query string."""
    model = get_embedding_model()
    return model.embed_query(query)
