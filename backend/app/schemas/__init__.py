from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Any


# ─── User Schemas ────────────────────────────────────────────────────────────

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: str = "agent"


class UserCreate(UserBase):
    password: str = Field(min_length=8)


class UserRead(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ─── Message Schemas ─────────────────────────────────────────────────────────

class MessageRead(BaseModel):
    id: int
    role: str
    content: str
    is_internal: bool
    author_name: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class MessageCreate(BaseModel):
    content: str
    role: str = "agent"
    is_internal: bool = False


# ─── Ticket Schemas ───────────────────────────────────────────────────────────

class TicketCreate(BaseModel):
    title: str = Field(min_length=5, max_length=500)
    description: str = Field(min_length=10)
    customer_name: str
    customer_email: EmailStr


class TicketUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None
    priority: str | None = None
    category: str | None = None
    assigned_agent_id: int | None = None
    final_response: str | None = None
    ai_response_approved: bool | None = None


class TicketRead(BaseModel):
    id: int
    title: str
    description: str
    customer_name: str
    customer_email: str
    category: str | None
    priority: str
    status: str
    sentiment: str | None
    ai_response: str | None
    ai_response_approved: bool
    final_response: str | None
    agent_trace: dict | None
    assigned_agent_id: int | None
    resolved_at: datetime | None
    created_at: datetime
    updated_at: datetime
    messages: list[MessageRead] = []

    model_config = {"from_attributes": True}


class TicketListItem(BaseModel):
    id: int
    title: str
    customer_name: str
    customer_email: str
    category: str | None
    priority: str
    status: str
    sentiment: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ─── Agent Schemas ────────────────────────────────────────────────────────────

class AgentRunRequest(BaseModel):
    ticket_id: int


class AgentRunResponse(BaseModel):
    ticket_id: int
    status: str
    ai_response: str
    agent_trace: dict[str, Any]
    processing_time_ms: int


class ApproveResponseRequest(BaseModel):
    ticket_id: int
    approved: bool
    modified_response: str | None = None


# ─── Stats Schemas ────────────────────────────────────────────────────────────

class StatsResponse(BaseModel):
    total_tickets: int
    open_tickets: int
    in_progress_tickets: int
    resolved_tickets: int
    avg_resolution_time_hours: float
    tickets_by_category: dict[str, int]
    tickets_by_priority: dict[str, int]
    tickets_last_7_days: list[dict]
