"""
Unit tests for Document Processor Service
"""
import pytest
import tempfile
import os
from app.services.document_processor import DocumentProcessor, TextChunk


class TestDocumentProcessor:
    """Test document processing functionality."""

    def test_clean_text(self):
        """Test text cleaning."""
        dirty_text = "  Hello   World  \n\n\n\n  Test  "
        cleaned = DocumentProcessor.clean_text(dirty_text)
        
        assert "  " not in cleaned
        assert "\n\n\n" not in cleaned
        assert cleaned == "Hello World\n\nTest"

    def test_chunk_text(self):
        """Test text chunking."""
        text = "This is sentence one. This is sentence two. This is sentence three. This is sentence four. This is sentence five."
        
        chunks = DocumentProcessor.chunk_text(
            text,
            page_number=1,
            chunk_size=50,
            chunk_overlap=10
        )
        
        assert len(chunks) > 0
        assert all(isinstance(chunk, TextChunk) for chunk in chunks)
        assert all(chunk.page_number == 1 for chunk in chunks)

    def test_chunk_text_empty(self):
        """Test chunking empty text."""
        chunks = DocumentProcessor.chunk_text("", page_number=1)
        assert len(chunks) == 0

    def test_text_chunk_creation(self):
        """Test TextChunk dataclass."""
        chunk = TextChunk(
            content="Test content",
            page_number=1,
            metadata={"doc": "test"}
        )
        
        assert chunk.content == "Test content"
        assert chunk.page_number == 1
        assert chunk.metadata["doc"] == "test"
        assert chunk.chunk_id  # Should auto-generate

    def test_extract_text_file(self):
        """Test extracting from text file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Test content\nLine 2\nLine 3")
            temp_path = f.name
        
        try:
            pages = DocumentProcessor.extract_text(temp_path)
            assert len(pages) == 1
            assert "Test content" in pages[0][0]
            assert pages[0][1] == 1  # page number
        finally:
            os.unlink(temp_path)

    def test_unsupported_file_type(self):
        """Test handling unsupported file types."""
        with pytest.raises(ValueError, match="Unsupported file type"):
            DocumentProcessor.extract_text("test.xyz")


class TestTextChunk:
    """Test TextChunk dataclass."""

    def test_default_metadata(self):
        """Test default metadata initialization."""
        chunk = TextChunk(content="test")
        assert chunk.metadata == {}

    def test_auto_chunk_id(self):
        """Test automatic chunk ID generation."""
        chunk = TextChunk(content="test")
        assert chunk.chunk_id != ""
        assert len(chunk.chunk_id) > 0
