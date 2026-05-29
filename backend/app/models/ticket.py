from sqlalchemy import String, Text, DateTime, Integer, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    customer_name: Mapped[str] = mapped_column(String(255), nullable=False)
    customer_email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)

    # Classification by Triage Agent
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    priority: Mapped[str] = mapped_column(String(50), default="medium")
    status: Mapped[str] = mapped_column(String(50), default="open", index=True)
    sentiment: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # Agent assignment
    assigned_agent_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=True
    )

    # AI Generated response
    ai_response: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_response_approved: Mapped[bool] = mapped_column(default=False)
    final_response: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Agent trace (JSON)
    agent_trace: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Timing
    resolved_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    assigned_agent: Mapped["User | None"] = relationship("User", back_populates="tickets", foreign_keys=[assigned_agent_id])
    messages: Mapped[list["Message"]] = relationship("Message", back_populates="ticket", cascade="all, delete-orphan")
