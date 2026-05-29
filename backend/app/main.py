import os
import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.core.config import settings
from app.core.database import create_tables
from app.core.security import get_password_hash
from app.routers import auth, tickets, agents, stats

logger = structlog.get_logger()


async def seed_admin_user():
    """Create default admin user if not present."""
    from app.core.database import AsyncSessionLocal
    from app.models.user import User
    from sqlalchemy import select

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.email == settings.ADMIN_EMAIL))
        if not result.scalar_one_or_none():
            admin = User(
                email=settings.ADMIN_EMAIL,
                full_name="Admin",
                role="admin",
                hashed_password=get_password_hash(settings.ADMIN_PASSWORD),
            )
            db.add(admin)
            await db.commit()
            logger.info("Default admin created", email=settings.ADMIN_EMAIL)


async def init_knowledge_base():
    """Seed ChromaDB knowledge base on startup."""
    try:
        from app.rag.knowledge_base import seed_knowledge_base
        count = await seed_knowledge_base()
        logger.info("Knowledge base ready", documents=count)
    except Exception as e:
        logger.warning("Knowledge base init skipped", error=str(e))


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Agentic Support AI", version=settings.APP_VERSION)
    os.makedirs("data/chroma", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    await create_tables()
    await seed_admin_user()
    await init_knowledge_base()
    logger.info("Application ready")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Intelligent Customer Support powered by Agentic AI (LangGraph + RAG)",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Routers
app.include_router(auth.router, prefix="/api")
app.include_router(tickets.router, prefix="/api")
app.include_router(agents.router, prefix="/api")
app.include_router(stats.router, prefix="/api")


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": settings.APP_VERSION, "env": settings.ENVIRONMENT}
