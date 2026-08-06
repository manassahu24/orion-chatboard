"""
Orion AI Backend - Pydantic Schemas
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from enum import Enum


# ============ Enums ============

class LeadStatusEnum(str, Enum):
    NEW = "new"
    QUALIFIED = "qualified"
    CONTACTED = "contacted"
    CONVERTED = "converted"
    CLOSED = "closed"


class DocumentTypeEnum(str, Enum):
    CATALOGUE = "catalogue"
    DATASHEET = "datasheet"
    CERTIFICATE = "certificate"
    BROCHURE = "brochure"
    MANUAL = "manual"
    FAQ = "faq"
    COMPANY_PROFILE = "company_profile"


class ChannelEnum(str, Enum):
    WEBSITE = "website"
    WHATSAPP = "whatsapp"
    API = "api"


# ============ Chat Schemas ============

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)
    conversation_id: Optional[str] = None
    channel: ChannelEnum = ChannelEnum.WEBSITE
    metadata: Optional[Dict[str, Any]] = None


class SourceReference(BaseModel):
    document_name: str
    page_number: Optional[int] = None
    chunk_text: Optional[str] = None
    relevance_score: Optional[float] = None


class ProductRecommendation(BaseModel):
    name: str
    construction: Optional[str] = None
    diameter: Optional[str] = None
    applications: List[str] = []
    breaking_strength: Optional[str] = None
    advantages: List[str] = []
    datasheet_url: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    conversation_id: str
    sources: List[SourceReference] = []
    products: List[ProductRecommendation] = []
    intent: Optional[str] = None
    confidence: Optional[float] = None
    requires_human: bool = False
    follow_up_questions: List[str] = []
    download_urls: List[str] = []


# ============ Conversation Schemas ============

class ConversationCreate(BaseModel):
    channel: ChannelEnum = ChannelEnum.WEBSITE
    metadata: Optional[Dict[str, Any]] = None


class MessageOut(BaseModel):
    id: UUID
    role: str
    content: str
    sources: List[SourceReference] = []
    intent: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationOut(BaseModel):
    id: UUID
    session_id: str
    channel: str
    title: Optional[str] = None
    is_active: bool
    escalated: bool
    created_at: datetime
    updated_at: datetime
    messages: List[MessageOut] = []
    message_count: Optional[int] = None

    class Config:
        from_attributes = True


class ConversationSummary(BaseModel):
    id: UUID
    session_id: str
    channel: str
    title: Optional[str] = None
    is_active: bool
    escalated: bool
    message_count: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============ Lead Schemas ============

class LeadCreate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    application: Optional[str] = None
    requirement: Optional[str] = None
    quantity: Optional[str] = None
    timeline: Optional[str] = None
    budget: Optional[str] = None
    conversation_id: Optional[str] = None


class LeadUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    application: Optional[str] = None
    requirement: Optional[str] = None
    quantity: Optional[str] = None
    timeline: Optional[str] = None
    budget: Optional[str] = None
    status: Optional[LeadStatusEnum] = None
    score: Optional[int] = None
    assigned_to: Optional[str] = None
    notes: Optional[str] = None


class LeadOut(BaseModel):
    id: UUID
    conversation_id: Optional[UUID] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    application: Optional[str] = None
    requirement: Optional[str] = None
    quantity: Optional[str] = None
    timeline: Optional[str] = None
    budget: Optional[str] = None
    products_discussed: List[str] = []
    status: str
    score: int
    assigned_to: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============ Document Schemas ============

class DocumentUpload(BaseModel):
    document_type: DocumentTypeEnum
    description: Optional[str] = None
    download_url: Optional[str] = None


class DocumentOut(BaseModel):
    id: UUID
    filename: str
    original_filename: str
    document_type: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    description: Optional[str] = None
    download_url: Optional[str] = None
    chunk_count: int
    is_indexed: bool
    indexed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============ Feedback Schemas ============

class FeedbackCreate(BaseModel):
    conversation_id: str
    message_id: Optional[str] = None
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class FeedbackOut(BaseModel):
    id: UUID
    conversation_id: UUID
    message_id: Optional[UUID] = None
    rating: int
    comment: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ============ Auth Schemas ============

class UserCreate(BaseModel):
    email: str
    password: str = Field(..., min_length=8)
    full_name: str


class UserLogin(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Optional[Dict[str, Any]] = None


class UserOut(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ============ Analytics Schemas ============

class AnalyticsSummary(BaseModel):
    total_conversations: int
    total_messages: int
    total_leads: int
    leads_this_week: int
    avg_response_time: Optional[float] = None
    top_questions: List[Dict[str, Any]] = []
    top_products: List[Dict[str, Any]] = []
    conversations_by_day: List[Dict[str, Any]] = []
    satisfaction_score: Optional[float] = None
    escalation_rate: Optional[float] = None


class DocumentIndexStatus(BaseModel):
    total_documents: int
    indexed_documents: int
    total_chunks: int
    last_indexed: Optional[datetime] = None


# ============ Generic Response ============

class ApiResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None
