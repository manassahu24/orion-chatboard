"""
Orion AI Backend - Document Management API
"""
import os
import uuid
import logging
from typing import List, Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db
from app.core.config import get_settings
from app.models.models import Document, DocumentChunk
from app.schemas.schemas import DocumentOut, DocumentTypeEnum, DocumentIndexStatus
from app.services.document_processor import DocumentProcessor
from app.services.rag_pipeline import RAGPipeline

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter(prefix="/documents", tags=["Documents"])

_rag_pipeline = None


def get_rag() -> RAGPipeline:
    global _rag_pipeline
    if _rag_pipeline is None:
        _rag_pipeline = RAGPipeline()
    return _rag_pipeline


@router.post("/upload", response_model=DocumentOut)
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form(...),
    description: Optional[str] = Form(None),
    download_url: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a document and automatically index it for RAG.
    """
    # Validate file type
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in DocumentProcessor.SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Supported: {DocumentProcessor.SUPPORTED_EXTENSIONS}"
        )

    # Create upload directory
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    # Save file
    file_id = str(uuid.uuid4())
    filename = f"{file_id}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    # Create document record
    document = Document(
        filename=filename,
        original_filename=file.filename,
        document_type=document_type,
        file_path=file_path,
        file_size=len(content),
        mime_type=file.content_type,
        description=description,
        download_url=download_url
    )
    db.add(document)
    await db.flush()

    # Index the document
    rag = get_rag()
    try:
        metadata = {
            "document_name": file.filename,
            "document_type": document_type,
            "description": description or "",
            "download_url": download_url or ""
        }

        result = rag.index_document(
            file_path=file_path,
            document_id=str(document.id),
            document_metadata=metadata
        )

        document.chunk_count = result["chunks"]
        document.is_indexed = result["success"]
        document.indexed_at = datetime.utcnow() if result["success"] else None

        # Store chunk records in DB
        if result.get("vector_ids"):
            from app.services.document_processor import DocumentProcessor as DP
            chunks = DP.process_document(file_path, document_metadata=metadata)
            for i, (chunk, vector_id) in enumerate(zip(chunks, result["vector_ids"])):
                db_chunk = DocumentChunk(
                    document_id=document.id,
                    chunk_index=i,
                    content=chunk.content,
                    vector_id=vector_id,
                    page_number=chunk.page_number,
                    metadata_json=chunk.metadata
                )
                db.add(db_chunk)

    except Exception as e:
        logger.error(f"Document indexing error: {e}")
        document.is_indexed = False

    await db.flush()
    await db.refresh(document)

    return document


@router.get("", response_model=List[DocumentOut])
async def list_documents(
    document_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List all documents."""
    query = select(Document).order_by(Document.created_at.desc())

    if document_type:
        query = query.where(Document.document_type == document_type)

    result = await db.execute(query)
    documents = result.scalars().all()

    return documents


@router.get("/{document_id}", response_model=DocumentOut)
async def get_document(document_id: str, db: AsyncSession = Depends(get_db)):
    """Get a specific document."""
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return document


@router.post("/{document_id}/reindex")
async def reindex_document(document_id: str, db: AsyncSession = Depends(get_db)):
    """Re-index a specific document."""
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    rag = get_rag()
    metadata = {
        "document_name": document.original_filename,
        "document_type": document.document_type,
        "description": document.description or "",
        "download_url": document.download_url or ""
    }

    index_result = rag.index_document(
        file_path=document.file_path,
        document_id=str(document.id),
        document_metadata=metadata
    )

    document.chunk_count = index_result["chunks"]
    document.is_indexed = index_result["success"]
    document.indexed_at = datetime.utcnow() if index_result["success"] else None
    await db.flush()

    return index_result


@router.post("/reindex-all")
async def reindex_all_documents(db: AsyncSession = Depends(get_db)):
    """Re-index all documents."""
    result = await db.execute(select(Document).where(Document.is_active == True))
    documents = result.scalars().all()

    rag = get_rag()
    docs_to_index = []
    for doc in documents:
        docs_to_index.append({
            "file_path": doc.file_path,
            "document_id": str(doc.id),
            "metadata": {
                "document_name": doc.original_filename,
                "document_type": doc.document_type,
                "description": doc.description or "",
                "download_url": doc.download_url or ""
            }
        })

    index_result = rag.reindex_all_documents(docs_to_index)
    return index_result


@router.delete("/{document_id}")
async def delete_document(document_id: str, db: AsyncSession = Depends(get_db)):
    """Delete a document and its vectors."""
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Delete vectors from Qdrant
    rag = get_rag()
    try:
        rag.vector_db.delete_points_by_document(document_id)
    except Exception as e:
        logger.warning(f"Could not delete vectors: {e}")

    # Delete chunks from DB
    chunks_result = await db.execute(
        select(DocumentChunk).where(DocumentChunk.document_id == document.id)
    )
    chunks = chunks_result.scalars().all()
    for chunk in chunks:
        await db.delete(chunk)

    # Delete file
    if os.path.exists(document.file_path):
        os.remove(document.file_path)

    await db.delete(document)

    return {"success": True, "message": "Document deleted successfully"}


@router.get("/status/index", response_model=DocumentIndexStatus)
async def get_index_status(db: AsyncSession = Depends(get_db)):
    """Get document indexing status."""
    total_docs = await db.execute(select(func.count()).select_from(Document))
    indexed_docs = await db.execute(
        select(func.count()).select_from(Document).where(Document.is_indexed == True)
    )
    total_chunks = await db.execute(select(func.count()).select_from(DocumentChunk))

    # Get last indexed time
    last_indexed = await db.execute(
        select(Document.indexed_at)
        .where(Document.is_indexed == True)
        .order_by(Document.indexed_at.desc())
        .limit(1)
    )
    last = last_indexed.scalar_one_or_none()

    return DocumentIndexStatus(
        total_documents=total_docs.scalar() or 0,
        indexed_documents=indexed_docs.scalar() or 0,
        total_chunks=total_chunks.scalar() or 0,
        last_indexed=last
    )
