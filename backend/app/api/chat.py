"""
Orion AI Backend - Chat API Router
"""
import uuid
import logging
from typing import List
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db
from app.core.config import get_settings
from app.models.models import Conversation, Message, Analytics
from app.schemas.schemas import ChatRequest, ChatResponse, ConversationOut, ConversationSummary, MessageOut
from app.services.rag_pipeline import RAGPipeline

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter(prefix="/chat", tags=["Chat"])

# Initialize RAG pipeline (singleton)
_rag_pipeline = None


def get_rag_pipeline() -> RAGPipeline:
    global _rag_pipeline
    if _rag_pipeline is None:
        _rag_pipeline = RAGPipeline()
    return _rag_pipeline


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    """
    Main chat endpoint.
    Receives a user message and returns AI-generated response with sources.
    """
    rag = get_rag_pipeline()

    # Get or create conversation
    conversation = None
    if request.conversation_id:
        result = await db.execute(
            select(Conversation).where(Conversation.session_id == request.conversation_id)
        )
        conversation = result.scalar_one_or_none()

    if not conversation:
        session_id = request.conversation_id or str(uuid.uuid4())
        conversation = Conversation(
            session_id=session_id,
            channel=request.channel.value,
            metadata_json=request.metadata or {}
        )
        db.add(conversation)
        await db.flush()

    # Get conversation history for context
    history_result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at)
        .limit(20)
    )
    history_messages = history_result.scalars().all()

    conversation_history = [
        {"role": msg.role, "content": msg.content}
        for msg in history_messages
    ]

    # Save user message
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
        metadata_json=request.metadata or {}
    )
    db.add(user_message)
    await db.flush()

    # Process through RAG pipeline
    try:
        rag_response = rag.query(
            user_message=request.message,
            conversation_history=conversation_history,
            top_k=settings.TOP_K_RESULTS
        )
    except Exception as e:
        logger.error(f"RAG pipeline error: {e}")
        rag_response = {
            "answer": "I apologize, I'm experiencing a temporary issue. Please try again in a moment, or I can connect you with our sales team.",
            "sources": [],
            "products": [],
            "follow_up_questions": ["Would you like to speak with our sales team?"],
            "download_urls": [],
            "intent": "error",
            "confidence": 0.0,
            "requires_human": True
        }

    # Save assistant message
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=rag_response["answer"],
        sources=[s.__dict__ if hasattr(s, '__dict__') else s for s in rag_response.get("sources", [])],
        intent=rag_response.get("intent"),
        confidence=rag_response.get("confidence"),
        metadata_json={
            "products": rag_response.get("products", []),
            "requires_human": rag_response.get("requires_human", False)
        }
    )
    db.add(assistant_message)

    # Update conversation title if first message
    if not conversation.title and len(history_messages) == 0:
        conversation.title = request.message[:100]

    # Update escalation status
    if rag_response.get("requires_human"):
        conversation.escalated = True
        conversation.escalated_at = datetime.utcnow()

    # Track analytics
    analytics_event = Analytics(
        event_type="chat_message",
        event_data={
            "intent": rag_response.get("intent"),
            "confidence": rag_response.get("confidence"),
            "source_count": len(rag_response.get("sources", []))
        },
        conversation_id=conversation.id
    )
    db.add(analytics_event)

    await db.flush()

    return ChatResponse(
        answer=rag_response["answer"],
        conversation_id=conversation.session_id,
        sources=rag_response.get("sources", []),
        products=rag_response.get("products", []),
        intent=rag_response.get("intent"),
        confidence=rag_response.get("confidence"),
        requires_human=rag_response.get("requires_human", False),
        follow_up_questions=rag_response.get("follow_up_questions", []),
        download_urls=rag_response.get("download_urls", [])
    )


@router.get("/conversations", response_model=List[ConversationSummary])
async def list_conversations(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """List all conversations (admin endpoint)."""
    result = await db.execute(
        select(Conversation)
        .order_by(Conversation.updated_at.desc())
        .offset(skip)
        .limit(limit)
    )
    conversations = result.scalars().all()

    summaries = []
    for conv in conversations:
        msg_count = await db.execute(
            select(func.count()).select_from(Message).where(Message.conversation_id == conv.id)
        )
        count = msg_count.scalar() or 0

        summaries.append(ConversationSummary(
            id=conv.id,
            session_id=conv.session_id,
            channel=conv.channel,
            title=conv.title,
            is_active=conv.is_active,
            escalated=conv.escalated,
            message_count=count,
            created_at=conv.created_at,
            updated_at=conv.updated_at
        ))

    return summaries


@router.get("/conversations/{session_id}", response_model=ConversationOut)
async def get_conversation(session_id: str, db: AsyncSession = Depends(get_db)):
    """Get a specific conversation with all messages."""
    result = await db.execute(
        select(Conversation).where(Conversation.session_id == session_id)
    )
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages_result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at)
    )
    messages = messages_result.scalars().all()

    msg_count = await db.execute(
        select(func.count()).select_from(Message).where(Message.conversation_id == conversation.id)
    )

    return ConversationOut(
        id=conversation.id,
        session_id=conversation.session_id,
        channel=conversation.channel,
        title=conversation.title,
        is_active=conversation.is_active,
        escalated=conversation.escalated,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        messages=[
            MessageOut(
                id=msg.id,
                role=msg.role,
                content=msg.content,
                sources=msg.sources or [],
                intent=msg.intent,
                created_at=msg.created_at
            )
            for msg in messages
        ],
        message_count=msg_count.scalar() or 0
    )
