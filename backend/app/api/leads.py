"""
Orion AI Backend - Lead Management API
"""
import logging
from typing import List, Optional
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update

from app.core.database import get_db
from app.models.models import Lead, Conversation, LeadStatus
from app.schemas.schemas import LeadCreate, LeadUpdate, LeadOut

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/leads", tags=["Leads"])


@router.post("", response_model=LeadOut)
async def create_lead(lead_data: LeadCreate, db: AsyncSession = Depends(get_db)):
    """Create a new sales lead."""
    lead = Lead(
        name=lead_data.name,
        email=lead_data.email,
        phone=lead_data.phone,
        company=lead_data.company,
        industry=lead_data.industry,
        country=lead_data.country,
        application=lead_data.application,
        requirement=lead_data.requirement,
        quantity=lead_data.quantity,
        timeline=lead_data.timeline,
        budget=lead_data.budget
    )

    # Link to conversation if provided
    if lead_data.conversation_id:
        result = await db.execute(
            select(Conversation).where(Conversation.session_id == lead_data.conversation_id)
        )
        conversation = result.scalar_one_or_none()
        if conversation:
            lead.conversation_id = conversation.id

    # Auto-score the lead
    lead.score = _calculate_lead_score(lead_data)

    db.add(lead)
    await db.flush()
    await db.refresh(lead)

    return lead


@router.get("", response_model=List[LeadOut])
async def list_leads(
    skip: int = 0,
    limit: int = 50,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List all leads with optional status filter."""
    query = select(Lead).order_by(Lead.created_at.desc())

    if status:
        query = query.where(Lead.status == status)

    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    leads = result.scalars().all()

    return leads


@router.get("/{lead_id}", response_model=LeadOut)
async def get_lead(lead_id: str, db: AsyncSession = Depends(get_db)):
    """Get a specific lead."""
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    return lead


@router.put("/{lead_id}", response_model=LeadOut)
async def update_lead(
    lead_id: str,
    lead_data: LeadUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a lead."""
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    update_data = lead_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if value is not None:
            setattr(lead, key, value)

    lead.updated_at = datetime.utcnow()
    await db.flush()
    await db.refresh(lead)

    return lead


@router.delete("/{lead_id}")
async def delete_lead(lead_id: str, db: AsyncSession = Depends(get_db)):
    """Delete a lead."""
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    await db.delete(lead)
    return {"success": True, "message": "Lead deleted successfully"}


def _calculate_lead_score(lead_data) -> int:
    """Calculate lead score based on completeness and quality."""
    score = 0

    # Contact information completeness
    if lead_data.name:
        score += 10
    if lead_data.email:
        score += 15
    if lead_data.phone:
        score += 15
    if lead_data.company:
        score += 15

    # Business information
    if lead_data.industry:
        score += 10
    if lead_data.application:
        score += 10
    if lead_data.requirement:
        score += 10
    if lead_data.quantity:
        score += 5
    if lead_data.timeline:
        score += 5
    if lead_data.budget:
        score += 5

    return min(score, 100)
