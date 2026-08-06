"""
Orion AI Backend - Feedback API
"""
import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.models import Feedback, Conversation, Message
from app.schemas.schemas import FeedbackCreate, FeedbackOut

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/feedback", tags=["Feedback"])


@router.post("", response_model=FeedbackOut)
async def create_feedback(feedback_data: FeedbackCreate, db: AsyncSession = Depends(get_db)):
    """Submit feedback for a conversation or message."""
    # Verify conversation exists
    result = await db.execute(
        select(Conversation).where(Conversation.session_id == feedback_data.conversation_id)
    )
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    feedback = Feedback(
        conversation_id=conversation.id,
        rating=feedback_data.rating,
        comment=feedback_data.comment
    )

    # Link to specific message if provided
    if feedback_data.message_id:
        msg_result = await db.execute(
            select(Message).where(Message.id == feedback_data.message_id)
        )
        message = msg_result.scalar_one_or_none()
        if message:
            feedback.message_id = message.id

    db.add(feedback)
    await db.flush()
    await db.refresh(feedback)

    return feedback


@router.get("", response_model=List[FeedbackOut])
async def list_feedback(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """List all feedback (admin)."""
    result = await db.execute(
        select(Feedback)
        .order_by(Feedback.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    feedbacks = result.scalars().all()
    return feedbacks
