import time
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.ticket import Ticket
from app.models.message import Message
from app.models.user import User
from app.schemas import AgentRunRequest, AgentRunResponse, ApproveResponseRequest, TicketRead
from app.graph.workflow import run_agentic_workflow
import structlog

logger = structlog.get_logger()
router = APIRouter(prefix="/agents", tags=["Agents"])


@router.post("/run", response_model=AgentRunResponse)
async def trigger_agent_workflow(
    payload: AgentRunRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Trigger the full multi-agent workflow for a ticket."""
    result = await db.execute(
        select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == payload.ticket_id)
    )
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if ticket.status == "resolved":
        raise HTTPException(status_code=400, detail="Cannot run agents on a resolved ticket")

    # Update status to in_progress
    ticket.status = "in_progress"
    await db.flush()

    start_time = time.monotonic()

    try:
        final_state = await run_agentic_workflow({
            "id": ticket.id,
            "title": ticket.title,
            "description": ticket.description,
            "customer_name": ticket.customer_name,
            "customer_email": ticket.customer_email,
        })
    except Exception as e:
        logger.error("Agent workflow failed", error=str(e), ticket_id=ticket.id)
        raise HTTPException(status_code=500, detail=f"Agent workflow failed: {str(e)}")

    elapsed_ms = int((time.monotonic() - start_time) * 1000)

    # Persist results back to ticket
    ticket.category = final_state.get("category", ticket.category)
    ticket.priority = final_state.get("priority", ticket.priority)
    ticket.sentiment = final_state.get("sentiment")
    ticket.ai_response = final_state.get("final_response")
    ticket.ai_response_approved = False
    ticket.agent_trace = {
        "steps": final_state.get("agent_steps", []),
        "triage_reasoning": final_state.get("triage_reasoning"),
        "requires_escalation": final_state.get("requires_escalation"),
        "knowledge_docs": len(final_state.get("retrieved_docs", [])),
        "confidence": final_state.get("response_confidence"),
        "suggested_actions": final_state.get("suggested_actions", []),
        "processing_ms": elapsed_ms,
    }

    # Add AI message to conversation
    ai_msg = Message(
        ticket_id=ticket.id,
        role="ai",
        content=final_state.get("final_response", ""),
        is_internal=True,
        author_name="AI Support Agent",
    )
    db.add(ai_msg)
    await db.flush()

    logger.info(
        "Agent workflow saved",
        ticket_id=ticket.id,
        elapsed_ms=elapsed_ms,
        confidence=final_state.get("response_confidence"),
    )

    return AgentRunResponse(
        ticket_id=ticket.id,
        status="success",
        ai_response=final_state.get("final_response", ""),
        agent_trace=ticket.agent_trace,
        processing_time_ms=elapsed_ms,
    )


@router.post("/approve", response_model=TicketRead)
async def approve_ai_response(
    payload: ApproveResponseRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Human-in-the-loop: approve or modify the AI-generated response."""
    result = await db.execute(
        select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == payload.ticket_id)
    )
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    ticket.ai_response_approved = payload.approved
    if payload.modified_response:
        ticket.final_response = payload.modified_response
    elif payload.approved:
        ticket.final_response = ticket.ai_response

    if payload.approved:
        # Add final agent response to conversation
        final_msg = Message(
            ticket_id=ticket.id,
            role="agent",
            content=ticket.final_response or "",
            is_internal=False,
            author_name=current_user.full_name,
            author_id=current_user.id,
        )
        db.add(final_msg)

    await db.flush()
    await db.refresh(ticket)

    result2 = await db.execute(
        select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket.id)
    )
    return TicketRead.model_validate(result2.scalar_one())


@router.get("/status/{ticket_id}")
async def get_agent_status(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Get agent trace and status for a ticket."""
    result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return {
        "ticket_id": ticket_id,
        "status": ticket.status,
        "agent_trace": ticket.agent_trace,
        "ai_response": ticket.ai_response,
        "ai_response_approved": ticket.ai_response_approved,
        "confidence": ticket.agent_trace.get("confidence") if ticket.agent_trace else None,
    }
