"""
Orion AI Backend - Analytics API
"""
import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.core.database import get_db
from app.models.models import Conversation, Message, Lead, Feedback, Analytics
from app.schemas.schemas import AnalyticsSummary

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
async def get_analytics_summary(
    days: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db)
):
    """Get analytics summary for dashboard."""
    start_date = datetime.utcnow() - timedelta(days=days)
    week_ago = datetime.utcnow() - timedelta(days=7)

    # Total conversations
    total_conv = await db.execute(
        select(func.count()).select_from(Conversation)
        .where(Conversation.created_at >= start_date)
    )
    total_conversations = total_conv.scalar() or 0

    # Total messages
    total_msg = await db.execute(
        select(func.count()).select_from(Message)
        .join(Conversation)
        .where(Conversation.created_at >= start_date)
    )
    total_messages = total_msg.scalar() or 0

    # Total leads
    total_ld = await db.execute(
        select(func.count()).select_from(Lead)
        .where(Lead.created_at >= start_date)
    )
    total_leads = total_ld.scalar() or 0

    # Leads this week
    week_leads = await db.execute(
        select(func.count()).select_from(Lead)
        .where(Lead.created_at >= week_ago)
    )
    leads_this_week = week_leads.scalar() or 0

    # Conversations by day
    conv_by_day = await db.execute(
        select(
            func.date(Conversation.created_at).label('date'),
            func.count().label('count')
        )
        .where(Conversation.created_at >= start_date)
        .group_by(func.date(Conversation.created_at))
        .order_by(func.date(Conversation.created_at))
    )
    conversations_by_day = [
        {"date": str(row.date), "count": row.count}
        for row in conv_by_day.all()
    ]

    # Top questions (most common user messages)
    top_q = await db.execute(
        select(
            Message.content,
            func.count().label('count')
        )
        .where(Message.role == "user")
        .group_by(Message.content)
        .order_by(desc('count'))
        .limit(10)
    )
    top_questions = [
        {"question": row.content[:100], "count": row.count}
        for row in top_q.all()
    ]

    # Satisfaction score (average rating)
    avg_rating = await db.execute(
        select(func.avg(Feedback.rating))
        .where(Feedback.created_at >= start_date)
    )
    satisfaction_score = avg_rating.scalar()

    # Escalation rate
    escalated_conv = await db.execute(
        select(func.count()).select_from(Conversation)
        .where(Conversation.created_at >= start_date)
        .where(Conversation.escalated == True)
    )
    escalated_count = escalated_conv.scalar() or 0
    escalation_rate = (escalated_count / total_conversations * 100) if total_conversations > 0 else 0

    return AnalyticsSummary(
        total_conversations=total_conversations,
        total_messages=total_messages,
        total_leads=total_leads,
        leads_this_week=leads_this_week,
        avg_response_time=None,  # TODO: Calculate from message timestamps
        top_questions=top_questions,
        top_products=[],  # TODO: Extract from message metadata
        conversations_by_day=conversations_by_day,
        satisfaction_score=round(satisfaction_score, 2) if satisfaction_score else None,
        escalation_rate=round(escalation_rate, 2)
    )


@router.get("/events")
async def get_analytics_events(
    event_type: str = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Get analytics events."""
    query = select(Analytics).order_by(Analytics.created_at.desc())

    if event_type:
        query = query.where(Analytics.event_type == event_type)

    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    events = result.scalars().all()

    return [
        {
            "id": str(e.id),
            "event_type": e.event_type,
            "event_data": e.event_data,
            "created_at": e.created_at.isoformat()
        }
        for e in events
    ]
