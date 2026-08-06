"""
Orion AI Backend - Document Processing Service
Handles PDF/text extraction, cleaning, and chunking.
"""
import os
import re
import uuid
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

import fitz  # PyMuPDF

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


@dataclass
class TextChunk:
    """A chunk of text from a document."""
    content: str
    page_number: Optional[int] = None
    metadata: Dict[str, Any] = None
    chunk_id: str = ""

    def __post_init__(self):
        if not self.chunk_id:
            self.chunk_id = str(uuid.uuid4())
        if self.metadata is None:
            self.metadata = {}


class DocumentProcessor:
    """Processes documents: extract, clean, chunk."""

    SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".docx", ".doc"}

    @staticmethod
    def extract_text(file_path: str) -> List[Tuple[str, int]]:
        """
        Extract text from a document file.
        Returns list of (text, page_number) tuples.
        """
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".pdf":
            return DocumentProcessor._extract_pdf(file_path)
        elif ext == ".docx":
            return DocumentProcessor._extract_docx(file_path)
        elif ext in (".txt", ".md"):
            return DocumentProcessor._extract_text_file(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

    @staticmethod
    def _extract_pdf(file_path: str) -> List[Tuple[str, int]]:
        """Extract text from PDF using PyMuPDF."""
        pages = []
        try:
            doc = fitz.open(file_path)
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text("text")
                if text.strip():
                    pages.append((text, page_num + 1))
            doc.close()
        except Exception as e:
            logger.error(f"Error extracting PDF {file_path}: {e}")
            raise
        return pages

    @staticmethod
    def _extract_docx(file_path: str) -> List[Tuple[str, int]]:
        """Extract text from DOCX."""
        from docx import Document
        try:
            doc = Document(file_path)
            full_text = "\n".join([para.text for para in doc.paragraphs])
            return [(full_text, 1)]
        except Exception as e:
            logger.error(f"Error extracting DOCX {file_path}: {e}")
            raise

    @staticmethod
    def _extract_text_file(file_path: str) -> List[Tuple[str, int]]:
        """Extract text from plain text files."""
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        return [(text, 1)]

    @staticmethod
    def clean_text(text: str) -> str:
        """Clean extracted text."""
        # Remove excessive whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {2,}', ' ', text)
        # Remove special characters that are not useful
        text = re.sub(r'[^\x20-\x7E\n\t]', '', text)
        # Remove empty lines at start/end
        text = text.strip()
        return text

    @staticmethod
    def chunk_text(
        text: str,
        page_number: Optional[int] = None,
        chunk_size: int = None,
        chunk_overlap: int = None,
        document_metadata: Dict[str, Any] = None
    ) -> List[TextChunk]:
        """
        Split text into overlapping chunks.
        Uses sentence-aware chunking to avoid breaking mid-sentence.
        """
        if chunk_size is None:
            chunk_size = settings.CHUNK_SIZE
        if chunk_overlap is None:
            chunk_overlap = settings.CHUNK_OVERLAP
        if document_metadata is None:
            document_metadata = {}

        chunks = []

        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)

        current_chunk = ""
        for sentence in sentences:
            if len(current_chunk) + len(sentence) + 1 > chunk_size and current_chunk:
                # Save current chunk
                chunk = TextChunk(
                    content=current_chunk.strip(),
                    page_number=page_number,
                    metadata={**document_metadata}
                )
                chunks.append(chunk)

                # Keep overlap
                words = current_chunk.split()
                overlap_text = ""
                for word in reversed(words):
                    if len(overlap_text) + len(word) + 1 > chunk_overlap:
                        break
                    overlap_text = word + " " + overlap_text

                current_chunk = overlap_text.strip() + " " + sentence
            else:
                current_chunk += " " + sentence if current_chunk else sentence

        # Don't forget the last chunk
        if current_chunk.strip():
            chunk = TextChunk(
                content=current_chunk.strip(),
                page_number=page_number,
                metadata={**document_metadata}
            )
            chunks.append(chunk)

        return chunks

    @classmethod
    def process_document(
        cls,
        file_path: str,
        document_metadata: Dict[str, Any] = None
    ) -> List[TextChunk]:
        """
        Full document processing pipeline:
        Extract → Clean → Chunk
        """
        if document_metadata is None:
            document_metadata = {}

        pages = cls.extract_text(file_path)
        all_chunks = []

        for text, page_num in pages:
            cleaned = cls.clean_text(text)
            if cleaned:
                chunks = cls.chunk_text(
                    cleaned,
                    page_number=page_num,
                    document_metadata=document_metadata
                )
                all_chunks.extend(chunks)

        logger.info(
            f"Processed {file_path}: {len(pages)} pages, {len(all_chunks)} chunks"
        )
        return all_chunks
