#!/usr/bin/env python3
"""
scripts/seed_kb.py — CLI tool to manage the ChromaDB knowledge base.

Usage:
    python scripts/seed_kb.py seed          # Seed from knowledge_base.json
    python scripts/seed_kb.py seed --force  # Re-seed (delete existing + reseed)
    python scripts/seed_kb.py status        # Show collection stats
    python scripts/seed_kb.py reset         # Clear the collection
    python scripts/seed_kb.py search "how to reset password"
"""

import asyncio
import sys
import os

# Add backend root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import argparse
from app.rag.knowledge_base import seed_knowledge_base
from app.rag.retriever import get_vectorstore, retrieve_knowledge
import structlog

logger = structlog.get_logger()


async def cmd_seed(force: bool = False):
    print(f"{'Force re-seeding' if force else 'Seeding'} knowledge base...")
    if force:
        vs = get_vectorstore()
        vs._collection.delete(where={"source": {"$ne": ""}})
        print("Existing documents cleared.")
    count = await seed_knowledge_base(force=force)
    print(f"✅ Knowledge base ready with {count} documents.")


async def cmd_status():
    vs = get_vectorstore()
    count = vs._collection.count()
    print(f"📊 ChromaDB Collection: '{vs._collection.name}'")
    print(f"   Documents: {count}")
    print(f"   Persist dir: {vs._persist_directory if hasattr(vs, '_persist_directory') else 'N/A'}")


async def cmd_reset():
    confirm = input("⚠️  This will delete ALL documents. Type 'yes' to confirm: ")
    if confirm.strip().lower() != "yes":
        print("Cancelled.")
        return
    vs = get_vectorstore()
    vs._collection.delete(where={"source": {"$ne": ""}})
    print("✅ Collection cleared.")


async def cmd_search(query: str, k: int = 5):
    print(f"🔍 Searching: '{query}' (top {k})\n")
    docs = await retrieve_knowledge(query, k=k)
    if not docs:
        print("No results found.")
        return
    for i, doc in enumerate(docs, 1):
        title = doc["metadata"].get("title", "Untitled")
        category = doc["metadata"].get("category", "")
        score = doc["relevance_score"]
        print(f"[{i}] {title} ({category}) — score: {score}")
        print(f"    {doc['content'][:120]}...")
        print()


def main():
    parser = argparse.ArgumentParser(description="Agentic Support AI — Knowledge Base CLI")
    sub = parser.add_subparsers(dest="command")

    # seed
    seed_p = sub.add_parser("seed", help="Seed the knowledge base")
    seed_p.add_argument("--force", action="store_true", help="Force re-seed")

    # status
    sub.add_parser("status", help="Show collection stats")

    # reset
    sub.add_parser("reset", help="Clear all documents")

    # search
    search_p = sub.add_parser("search", help="Test semantic search")
    search_p.add_argument("query", type=str)
    search_p.add_argument("--k", type=int, default=5)

    args = parser.parse_args()

    if args.command == "seed":
        asyncio.run(cmd_seed(force=getattr(args, "force", False)))
    elif args.command == "status":
        asyncio.run(cmd_status())
    elif args.command == "reset":
        asyncio.run(cmd_reset())
    elif args.command == "search":
        asyncio.run(cmd_search(args.query, k=args.k))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
