"""
Orion AI Backend - RAG (Retrieval Augmented Generation) Pipeline
"""
import logging
from typing import List, Dict, Any, Optional

from app.services.document_processor import DocumentProcessor
from app.services.embedding_service import EmbeddingService
from app.services.vector_db import VectorDBService
from app.services.llm_service import LLMService
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class RAGPipeline:
    """
    Complete RAG pipeline: Document processing → Embedding → Storage → Retrieval → Generation
    """

    def __init__(self):
        self.document_processor = DocumentProcessor()
        self.embedding_service = EmbeddingService()
        self.vector_db = VectorDBService()
        self.llm_service = LLMService()

    def index_document(
        self,
        file_path: str,
        document_id: str,
        document_metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Index a document: extract, chunk, embed, store.
        Returns indexing statistics.
        """
        if document_metadata is None:
            document_metadata = {}

        # Add document ID to metadata
        document_metadata["document_id"] = document_id

        # Process document
        chunks = self.document_processor.process_document(
            file_path,
            document_metadata=document_metadata
        )

        if not chunks:
            return {
                "success": False,
                "message": "No text extracted from document",
                "chunks": 0
            }

        # Generate embeddings
        texts = [chunk.content for chunk in chunks]
        embeddings = self.embedding_service.embed_texts(texts)

        # Prepare payloads
        payloads = []
        for chunk in chunks:
            payload = {
                "document_id": document_id,
                "chunk_id": chunk.chunk_id,
                "page_number": chunk.page_number,
                "content": chunk.content,
                **chunk.metadata
            }
            payloads.append(payload)

        # Store in vector DB
        vector_ids = self.vector_db.upsert_points(
            vectors=embeddings,
            payloads=payloads
        )

        return {
            "success": True,
            "message": f"Indexed {len(chunks)} chunks",
            "chunks": len(chunks),
            "vector_ids": vector_ids
        }

    def query(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]] = None,
        top_k: int = None
    ) -> Dict[str, Any]:
        """
        Process a user query through the RAG pipeline.
        Returns response with sources.
        """
        if top_k is None:
            top_k = settings.TOP_K_RESULTS

        # Detect intent
        intent = self.llm_service.detect_intent(user_message)
        logger.info(f"Detected intent: {intent} for message: {user_message[:50]}")

        # Generate query embedding
        query_embedding = self.embedding_service.embed_query(user_message)

        # Search vector DB
        search_results = self.vector_db.search(
            query_vector=query_embedding,
            top_k=top_k,
            score_threshold=0.3
        )

        # Build context from search results
        context = self._build_context(search_results)

        # Build sources list
        sources = self._build_sources(search_results)

        # Generate response
        response = self.llm_service.generate_response(
            user_message=user_message,
            context=context,
            conversation_history=conversation_history,
            intent=intent
        )

        # Calculate confidence
        confidence = self._calculate_confidence(search_results, response)

        # Determine if human handoff is needed
        requires_human = self._should_handoff(confidence, intent, user_message)

        return {
            "answer": response["answer"],
            "sources": sources,
            "products": response.get("products", []),
            "follow_up_questions": response.get("follow_up_questions", []),
            "download_urls": response.get("download_urls", []),
            "intent": intent,
            "confidence": confidence,
            "requires_human": requires_human or response.get("requires_human", False)
        }

    def _build_context(self, search_results: List[Dict[str, Any]]) -> str:
        """Build context string from search results."""
        if not search_results:
            return ""

        context_parts = []
        for i, result in enumerate(search_results, 1):
            payload = result.get("payload", {})
            content = payload.get("content", "")
            doc_name = payload.get("document_name", payload.get("filename", "Unknown"))
            page = payload.get("page_number", "N/A")
            score = result.get("score", 0)

            context_parts.append(
                f"[Document {i}: {doc_name}, Page {page}, Relevance: {score:.2f}]\n{content}"
            )

        return "\n\n".join(context_parts)

    def _build_sources(self, search_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Build sources list from search results."""
        sources = []
        seen_docs = set()

        for result in search_results:
            payload = result.get("payload", {})
            doc_name = payload.get("document_name", payload.get("filename", "Unknown"))
            page = payload.get("page_number")
            score = result.get("score", 0)

            # Avoid duplicate sources
            source_key = f"{doc_name}_{page}"
            if source_key in seen_docs:
                continue
            seen_docs.add(source_key)

            sources.append({
                "document_name": doc_name,
                "page_number": page,
                "chunk_text": payload.get("content", "")[:200] + "..." if len(payload.get("content", "")) > 200 else payload.get("content", ""),
                "relevance_score": round(score, 3)
            })

        return sources

    def _calculate_confidence(
        self,
        search_results: List[Dict[str, Any]],
        response: Dict[str, Any]
    ) -> float:
        """Calculate confidence score for the response."""
        if not search_results:
            return 0.3

        # Average score of top results
        scores = [r.get("score", 0) for r in search_results[:3]]
        avg_score = sum(scores) / len(scores) if scores else 0

        # LLM confidence
        llm_confidence = response.get("confidence", 0.7)

        # Combined confidence
        confidence = (avg_score * 0.6) + (llm_confidence * 0.4)

        return round(confidence, 3)

    def _should_handoff(
        self,
        confidence: float,
        intent: str,
        message: str
    ) -> bool:
        """Determine if conversation should be handed off to human."""
        # Low confidence
        if confidence < settings.CONFIDENCE_THRESHOLD:
            return True

        # Explicit handoff request
        if intent == "handoff":
            return True

        # Complex keywords that might need human
        complex_keywords = ["complaint", "refund", "legal", "contract", "dispute"]
        message_lower = message.lower()
        if any(keyword in message_lower for keyword in complex_keywords):
            return True

        return False

    def reindex_all_documents(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Re-index all documents.
        documents: list of {file_path, document_id, metadata}
        """
        results = []
        for doc in documents:
            try:
                # Delete existing vectors
                self.vector_db.delete_points_by_document(doc["document_id"])

                # Re-index
                result = self.index_document(
                    file_path=doc["file_path"],
                    document_id=doc["document_id"],
                    document_metadata=doc.get("metadata", {})
                )
                results.append({
                    "document_id": doc["document_id"],
                    "success": result["success"],
                    "chunks": result["chunks"]
                })
            except Exception as e:
                logger.error(f"Error reindexing document {doc['document_id']}: {e}")
                results.append({
                    "document_id": doc["document_id"],
                    "success": False,
                    "error": str(e)
                })

        return {
            "total": len(documents),
            "successful": sum(1 for r in results if r["success"]),
            "failed": sum(1 for r in results if not r["success"]),
            "results": results
        }

    def get_status(self) -> Dict[str, Any]:
        """Get RAG pipeline status."""
        collection_info = self.vector_db.get_collection_info()
        return {
            "vector_db": collection_info,
            "llm_available": self.llm_service.available,
            "embedding_provider": self.embedding_service.provider
        }
