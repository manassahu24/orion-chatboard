"""
Orion AI Backend - Embedding Service
"""
import logging
from typing import List, Optional

import google.generativeai as genai

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class EmbeddingService:
    """Generates text embeddings using Gemini or OpenAI."""

    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.provider = "gemini"
        elif settings.OPENAI_API_KEY:
            self.provider = "openai"
        else:
            logger.warning("No embedding API key configured. Using mock embeddings.")
            self.provider = "mock"

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        return self.embed_texts([text])[0]

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        if self.provider == "gemini":
            return self._embed_gemini(texts)
        elif self.provider == "openai":
            return self._embed_openai(texts)
        else:
            return self._embed_mock(texts)

    def _embed_gemini(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using Gemini."""
        embeddings = []
        batch_size = 100  # Gemini batch limit

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            try:
                result = genai.embed_content(
                    model="embedding-001",
                    content=batch,
                    task_type="retrieval_document"
                )
                embeddings.extend(result["embedding"])
            except Exception as e:
                logger.error(f"Gemini embedding error: {e}")
                raise

        return embeddings

    def _embed_openai(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using OpenAI."""
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        try:
            response = client.embeddings.create(
                input=texts,
                model="text-embedding-3-small"
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            logger.error(f"OpenAI embedding error: {e}")
            raise

    def _embed_mock(self, texts: List[str]) -> List[List[float]]:
        """Generate mock embeddings for development."""
        import hashlib
        embeddings = []
        for text in texts:
            hash_bytes = hashlib.sha256(text.encode()).digest()
            # Create a deterministic mock embedding
            embedding = []
            for i in range(settings.EMBEDDING_DIMENSION):
                val = (hash_bytes[i % len(hash_bytes)] / 255.0) * 2 - 1
                embedding.append(val)
            # Normalize
            magnitude = sum(x**2 for x in embedding) ** 0.5
            embedding = [x / magnitude for x in embedding]
            embeddings.append(embedding)
        return embeddings

    def embed_query(self, text: str) -> List[float]:
        """Generate embedding for a search query."""
        if self.provider == "gemini":
            try:
                result = genai.embed_content(
                    model="embedding-001",
                    content=text,
                    task_type="retrieval_query"
                )
                return result["embedding"]
            except Exception as e:
                logger.error(f"Gemini query embedding error: {e}")
                raise
        else:
            return self.embed_text(text)
