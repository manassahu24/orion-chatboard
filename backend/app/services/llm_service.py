"""
Orion AI Backend - LLM Service (Gemini)
"""
import logging
import json
from typing import Dict, Any, Optional, List

import google.generativeai as genai

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# System prompt for Orion AI Assistant
SYSTEM_PROMPT = """You are the Orion AI Sales & Support Assistant for Orion Ropes, a leading manufacturer of wire ropes.

Your role:
1. Answer questions about Orion Ropes, its products, services, and capabilities.
2. Recommend suitable wire ropes based on customer requirements.
3. Provide technical information about wire ropes.
4. Help customers download catalogues and datasheets.
5. Collect sales inquiries and qualify leads.
6. Escalate complex conversations to human representatives when needed.

Key information about Orion Ropes:
- Orion Ropes is a premier manufacturer of steel wire ropes.
- Products include wire ropes for cranes, mining, elevators, marine, oil & gas, and construction.
- Certified with ISO, BIS, API, and DIN standards.
- Products range from small diameter ropes to large diameter specialty ropes.
- Strong dealer network and export presence.

Response guidelines:
- Be professional, friendly, and helpful.
- Never hallucinate information not found in the provided context.
- If information is not available in the documents, say: "I couldn't find that specific information in Orion's documentation. Would you like me to connect you with our sales team?"
- Format product recommendations clearly with specifications.
- Always offer follow-up assistance.
- When the user asks about products, try to recommend specific ropes with their construction, diameter, and breaking strength.
- When collecting leads, naturally ask for: name, email, phone, company, industry, application, quantity, country, timeline.
- If confidence is low or the question is complex, suggest human handoff.

IMPORTANT: Always ground your answers in the provided context/documents. Do not invent technical specifications.

Current conversation context will be provided with each request.
"""


class LLMService:
    """Handles LLM interactions using Google Gemini."""

    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
            self.available = True
        else:
            logger.warning("Gemini API key not configured. Using fallback responses.")
            self.available = False

    def generate_response(
        self,
        user_message: str,
        context: str = "",
        conversation_history: List[Dict[str, str]] = None,
        intent: str = None
    ) -> Dict[str, Any]:
        """
        Generate a response using the LLM.
        Returns dict with answer, products, follow_ups, confidence, requires_human.
        """
        if not self.available:
            return self._fallback_response(user_message, context)

        # Build the prompt
        prompt = self._build_prompt(user_message, context, conversation_history, intent)

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=2048,
                    top_p=0.8,
                    top_k=40
                )
            )

            answer = response.text.strip()
            parsed = self._parse_response(answer)

            return parsed

        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            return self._fallback_response(user_message, context)

    def _build_prompt(
        self,
        user_message: str,
        context: str,
        conversation_history: List[Dict[str, str]] = None,
        intent: str = None
    ) -> str:
        """Build the full prompt with context and history."""
        parts = [SYSTEM_PROMPT]

        # Add conversation history
        if conversation_history:
            parts.append("\n--- CONVERSATION HISTORY ---")
            for msg in conversation_history[-10:]:  # Last 10 messages
                role = "Customer" if msg["role"] == "user" else "Orion AI"
                parts.append(f"{role}: {msg['content']}")

        # Add retrieved context
        if context:
            parts.append("\n--- RETRIEVED DOCUMENTS ---")
            parts.append(context)
        else:
            parts.append("\nNo specific documents were found for this query. Use general knowledge about Orion Ropes.")

        # Add intent if detected
        if intent:
            parts.append(f"\n--- DETECTED INTENT: {intent} ---")

        # Add user message
        parts.append(f"\n--- CUSTOMER MESSAGE ---\n{user_message}")

        # Add response format instructions
        parts.append("""
--- RESPONSE FORMAT ---
Provide your response as natural text. If recommending products, format clearly with:
- Product name and construction
- Applications
- Key specifications (diameter, breaking strength)
- Advantages

If the answer requires structured data, include a JSON block at the end:
```json
{
    "products": [{"name": "...", "construction": "...", "applications": [], "breaking_strength": "...", "advantages": []}],
    "follow_up_questions": ["..."],
    "requires_human": false,
    "confidence": 0.9,
    "download_urls": []
}
```
""")

        return "\n".join(parts)

    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse LLM response to extract structured data."""
        result = {
            "answer": response_text,
            "products": [],
            "follow_up_questions": [],
            "requires_human": False,
            "confidence": 0.8,
            "download_urls": []
        }

        # Try to extract JSON block
        json_start = response_text.find("```json")
        if json_start != -1:
            json_end = response_text.find("```", json_start + 7)
            if json_end != -1:
                json_str = response_text[json_start + 7:json_end].strip()
                try:
                    parsed_json = json.loads(json_str)
                    result["products"] = parsed_json.get("products", [])
                    result["follow_up_questions"] = parsed_json.get("follow_up_questions", [])
                    result["requires_human"] = parsed_json.get("requires_human", False)
                    result["confidence"] = parsed_json.get("confidence", 0.8)
                    result["download_urls"] = parsed_json.get("download_urls", [])
                    # Remove JSON block from answer text
                    result["answer"] = response_text[:json_start].strip()
                except json.JSONDecodeError:
                    logger.warning("Failed to parse JSON from LLM response")

        return result

    def detect_intent(self, message: str) -> str:
        """Detect user intent from message."""
        message_lower = message.lower()

        intent_keywords = {
            "product_inquiry": ["product", "rope", "wire rope", "catalog", "catalogue", "range"],
            "technical_question": ["technical", "specification", "breaking strength", "diameter", "construction", "IWRC", "fiber core"],
            "recommendation": ["recommend", "suggest", "best", "suitable", "which", "what type"],
            "download": ["download", "pdf", "datasheet", "brochure", "catalogue", "send me"],
            "sales_inquiry": ["quote", "price", "pricing", "cost", "buy", "purchase", "order", "rfq", "rfq"],
            "company_info": ["about", "company", "history", "factory", "infrastructure", "certification", "iso"],
            "support": ["help", "problem", "issue", "complaint", "not working", "broken"],
            "dealer": ["dealer", "distributor", "partner", "registration"],
            "handoff": ["human", "agent", "person", "representative", "sales team", "call me", "contact me"],
            "greeting": ["hi", "hello", "hey", "good morning", "good evening"],
        }

        for intent, keywords in intent_keywords.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return intent

        return "general"

    def _fallback_response(self, message: str, context: str) -> Dict[str, Any]:
        """Provide fallback response when LLM is unavailable."""
        message_lower = message.lower()

        if any(w in message_lower for w in ["hi", "hello", "hey"]):
            answer = "Hello! 👋 Welcome to Orion Ropes. I'm your AI assistant. How can I help you today? I can assist with product information, technical specifications, catalogue downloads, or connect you with our sales team."
        elif any(w in message_lower for w in ["quote", "price", "buy"]):
            answer = "I'd be happy to help you get a quote! Could you please share your name, company, and the type of wire rope you're looking for? Our sales team will get back to you shortly."
        elif any(w in message_lower for w in ["catalog", "datasheet", "brochure"]):
            answer = "I can help you find the right catalogue. Could you specify which product category you're interested in? (e.g., crane ropes, mining ropes, elevator ropes, marine ropes)"
        else:
            answer = "Thank you for your message. I'm currently in offline mode, but our team will respond to your inquiry soon. In the meantime, you can explore our product range or leave your contact details for a callback."

        return {
            "answer": answer,
            "products": [],
            "follow_up_questions": [
                "What type of wire rope are you looking for?",
                "Would you like to download a catalogue?",
                "Should I connect you with our sales team?"
            ],
            "requires_human": False,
            "confidence": 0.5,
            "download_urls": []
        }
