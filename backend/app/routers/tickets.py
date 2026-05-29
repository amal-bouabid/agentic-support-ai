from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.ticket import Ticket
from app.models.message import Message
from app.models.user import User
from app.schemas import (
    TicketCreate, TicketUpdate, TicketRead, TicketListItem, MessageCreate, MessageRead
)
from datetime import datetime, timezone

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.get("", response_model=list[TicketListItem])
async def list_tickets(
    status: str | None = Query(None),
    priority: str | None = Query(None),
    category: str | None = Query(None),
    search: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = select(Ticket)
    if status:
        query = query.where(Ticket.status == status)
    if priority:
        query = query.where(Ticket.priority == priority)
    if category:
        query = query.where(Ticket.category == category)
    if search:
        query = query.where(
            Ticket.title.ilike(f"%{search}%") | Ticket.customer_email.ilike(f"%{search}%")
        )
    query = query.order_by(Ticket.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    tickets = result.scalars().all()
    return [TicketListItem.model_validate(t) for t in tickets]


@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    payload: TicketCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = Ticket(**payload.model_dump(), status="open", priority="medium")
    db.add(ticket)
    await db.flush()

    # Add initial customer message
    msg = Message(
        ticket_id=ticket.id,
        role="customer",
        content=payload.description,
        author_name=payload.customer_name,
    )
    db.add(msg)
    await db.flush()
    await db.refresh(ticket)

    result = await db.execute(
        select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket.id)
    )
    return TicketRead.model_validate(result.scalar_one())


@router.get("/{ticket_id}", response_model=TicketRead)
async def get_ticket(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return TicketRead.model_validate(ticket)


@router.patch("/{ticket_id}", response_model=TicketRead)
async def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket_id)
    )
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    update_data = payload.model_dump(exclude_none=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)

    if payload.status == "resolved" and not ticket.resolved_at:
        ticket.resolved_at = datetime.now(timezone.utc)

    await db.flush()
    await db.refresh(ticket)
    result2 = await db.execute(
        select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket_id)
    )
    return TicketRead.model_validate(result2.scalar_one())


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ticket(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    await db.delete(ticket)


@router.post("/{ticket_id}/messages", response_model=MessageRead, status_code=201)
async def add_message(
    ticket_id: int,
    payload: MessageCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Ticket not found")

    msg = Message(
        ticket_id=ticket_id,
        role=payload.role,
        content=payload.content,
        is_internal=payload.is_internal,
        author_name=current_user.full_name,
        author_id=current_user.id,
    )
    db.add(msg)
    await db.flush()
    await db.refresh(msg)
    return MessageRead.model_validate(msg)
