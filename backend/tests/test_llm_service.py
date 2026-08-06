"""
Unit tests for LLM Service
"""
import pytest
from app.services.llm_service import LLMService


class TestLLMService:
    """Test LLM service functionality."""

    def setup_method(self):
        self.llm = LLMService()

    def test_detect_intent_greeting(self):
        """Test greeting intent detection."""
        assert self.llm.detect_intent("Hello there!") == "greeting"
        assert self.llm.detect_intent("Hi, how are you?") == "greeting"

    def test_detect_intent_product(self):
        """Test product inquiry intent detection."""
        assert self.llm.detect_intent("Tell me about your wire rope products") == "product_inquiry"
        assert self.llm.detect_intent("I need a catalogue") == "product_inquiry"

    def test_detect_intent_technical(self):
        """Test technical question intent detection."""
        assert self.llm.detect_intent("What is the breaking strength?") == "technical_question"
        assert self.llm.detect_intent("Difference between IWRC and fiber core") == "technical_question"

    def test_detect_intent_sales(self):
        """Test sales inquiry intent detection."""
        assert self.llm.detect_intent("I want to get a quote") == "sales_inquiry"
        assert self.llm.detect_intent("What's the price?") == "sales_inquiry"

    def test_detect_intent_download(self):
        """Test download intent detection."""
        assert self.llm.detect_intent("Send me the PDF catalogue") == "download"
        assert self.llm.detect_intent("Can I download the datasheet?") == "download"

    def test_detect_intent_handoff(self):
        """Test handoff intent detection."""
        assert self.llm.detect_intent("I want to speak to a human") == "handoff"
        assert self.llm.detect_intent("Connect me to your sales team") == "handoff"

    def test_detect_intent_general(self):
        """Test general/unknown intent detection."""
        assert self.llm.detect_intent("Something completely unrelated") == "general"

    def test_parse_response_plain_text(self):
        """Test parsing response without JSON block."""
        response_text = "This is a plain text response without any JSON."
        result = self.llm._parse_response(response_text)
        
        assert result["answer"] == response_text
        assert result["products"] == []
        assert result["follow_up_questions"] == []
        assert result["requires_human"] == False

    def test_parse_response_with_json(self):
        """Test parsing response with JSON block."""
        response_text = '''Here is my recommendation.

```json
{
    "products": [{"name": "6x36 IWRC", "construction": "6x36"}],
    "follow_up_questions": ["Need more info?"],
    "requires_human": false,
    "confidence": 0.9,
    "download_urls": ["http://example.com/file.pdf"]
}
```'''
        
        result = self.llm._parse_response(response_text)
        
        assert "```json" not in result["answer"]
        assert len(result["products"]) == 1
        assert result["products"][0]["name"] == "6x36 IWRC"
        assert len(result["follow_up_questions"]) == 1
        assert result["confidence"] == 0.9
        assert result["download_urls"] == ["http://example.com/file.pdf"]

    def test_fallback_response_greeting(self):
        """Test fallback response for greetings."""
        result = self.llm._fallback_response("Hello", "")
        assert "Welcome" in result["answer"] or "Hello" in result["answer"]

    def test_fallback_response_quote(self):
        """Test fallback response for quote requests."""
        result = self.llm._fallback_response("I want a quote", "")
        assert "quote" in result["answer"].lower() or "name" in result["answer"].lower()
