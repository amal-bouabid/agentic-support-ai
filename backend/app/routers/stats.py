from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.ticket import Ticket
from app.models.user import User
from app.schemas import StatsResponse
from datetime import datetime, timedelta, timezone

router = APIRouter(prefix="/stats", tags=["Statistics"])


@router.get("", response_model=StatsResponse)
async def get_statistics(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    # Total and by status
    total_result = await db.execute(select(func.count(Ticket.id)))
    total = total_result.scalar() or 0

    open_result = await db.execute(select(func.count(Ticket.id)).where(Ticket.status == "open"))
    open_count = open_result.scalar() or 0

    ip_result = await db.execute(select(func.count(Ticket.id)).where(Ticket.status == "in_progress"))
    in_progress = ip_result.scalar() or 0

    resolved_result = await db.execute(select(func.count(Ticket.id)).where(Ticket.status == "resolved"))
    resolved = resolved_result.scalar() or 0

    # Avg resolution time (hours)
    resolved_tickets = await db.execute(
        select(Ticket.created_at, Ticket.resolved_at).where(
            Ticket.status == "resolved", Ticket.resolved_at.isnot(None)
        )
    )
    resolved_data = resolved_tickets.all()
    if resolved_data:
        total_hours = sum(
            (r.resolved_at - r.created_at).total_seconds() / 3600
            for r in resolved_data
            if r.resolved_at and r.created_at
        )
        avg_resolution = round(total_hours / len(resolved_data), 2)
    else:
        avg_resolution = 0.0

    # By category
    cat_result = await db.execute(
        select(Ticket.category, func.count(Ticket.id))
        .where(Ticket.category.isnot(None))
        .group_by(Ticket.category)
    )
    by_category = {row[0]: row[1] for row in cat_result.all() if row[0]}

    # By priority
    prio_result = await db.execute(
        select(Ticket.priority, func.count(Ticket.id)).group_by(Ticket.priority)
    )
    by_priority = {row[0]: row[1] for row in prio_result.all()}

    # Last 7 days
    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
    daily_result = await db.execute(
        select(
            func.date(Ticket.created_at).label("date"),
            func.count(Ticket.id).label("count"),
        )
        .where(Ticket.created_at >= seven_days_ago)
        .group_by(func.date(Ticket.created_at))
        .order_by(func.date(Ticket.created_at))
    )
    last_7_days = [{"date": str(row.date), "count": row.count} for row in daily_result.all()]

    return StatsResponse(
        total_tickets=total,
        open_tickets=open_count,
        in_progress_tickets=in_progress,
        resolved_tickets=resolved,
        avg_resolution_time_hours=avg_resolution,
        tickets_by_category=by_category,
        tickets_by_priority=by_priority,
        tickets_last_7_days=last_7_days,
    )
