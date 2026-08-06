# Orion AI - API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

Most admin endpoints require JWT authentication.

### Get Token
```bash
POST /auth/login
Content-Type: application/json

{
  "email": "admin@orion.com",
  "password": "your-password"
}
```

### Use Token
```bash
Authorization: Bearer <your-jwt-token>
```

---

## Chat API

### Send Message
```bash
POST /chat
Content-Type: application/json

{
  "message": "I need wire ropes for crane operations",
  "conversation_id": "optional-existing-id",
  "channel": "website"
}
```

**Response:**
```json
{
  "answer": "I'd be happy to help you find the right wire ropes for crane operations...",
  "conversation_id": "uuid-string",
  "sources": [
    {
      "document_name": "Crane Catalogue 2024.pdf",
      "page_number": 18,
      "relevance_score": 0.89
    }
  ],
  "products": [
    {
      "name": "6x36 IWRC",
      "construction": "6x36",
      "applications": ["Tower Cranes", "Mobile Cranes"],
      "breaking_strength": "580 kN",
      "advantages": ["High fatigue resistance", "Excellent flexibility"]
    }
  ],
  "intent": "product_inquiry",
  "confidence": 0.92,
  "requires_human": false,
  "follow_up_questions": [
    "What diameter do you need?",
    "What is the working load limit?"
  ],
  "download_urls": []
}
```

### List Conversations
```bash
GET /chat/conversations?skip=0&limit=50
Authorization: Bearer <token>
```

### Get Conversation
```bash
GET /chat/conversations/{session_id}
Authorization: Bearer <token>
```

---

## Leads API

### Create Lead
```bash
POST /leads
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@company.com",
  "phone": "+1234567890",
  "company": "ABC Corp",
  "industry": "Construction",
  "country": "USA",
  "application": "Tower crane ropes",
  "requirement": "Need 1000m of 28mm rope",
  "quantity": "1000 meters",
  "timeline": "2 weeks",
  "conversation_id": "optional-conversation-id"
}
```

### List Leads
```bash
GET /leads?status=new
Authorization: Bearer <token>
```

### Update Lead
```bash
PUT /leads/{lead_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "status": "qualified",
  "score": 85,
  "assigned_to": "sales-team"
}
```

### Delete Lead
```bash
DELETE /leads/{lead_id}
Authorization: Bearer <token>
```

---

## Documents API

### Upload Document
```bash
POST /documents/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data

file: <pdf-file>
document_type: catalogue
description: "Wire rope catalogue 2024"
```

**Document Types:**
- `catalogue`
- `datasheet`
- `certificate`
- `brochure`
- `manual`
- `faq`
- `company_profile`

### List Documents
```bash
GET /documents?document_type=catalogue
Authorization: Bearer <token>
```

### Re-index Document
```bash
POST /documents/{document_id}/reindex
Authorization: Bearer <token>
```

### Re-index All Documents
```bash
POST /documents/reindex-all
Authorization: Bearer <token>
```

### Delete Document
```bash
DELETE /documents/{document_id}
Authorization: Bearer <token>
```

### Get Index Status
```bash
GET /documents/status/index
Authorization: Bearer <token>
```

---

## Feedback API

### Submit Feedback
```bash
POST /feedback
Content-Type: application/json

{
  "conversation_id": "session-id",
  "message_id": "optional-message-id",
  "rating": 5,
  "comment": "Very helpful response!"
}
```

### List Feedback
```bash
GET /feedback?skip=0&limit=50
Authorization: Bearer <token>
```

---

## Analytics API

### Get Summary
```bash
GET /analytics/summary?days=30
Authorization: Bearer <token>
```

**Response:**
```json
{
  "total_conversations": 150,
  "total_messages": 450,
  "total_leads": 25,
  "leads_this_week": 8,
  "avg_response_time": 1.2,
  "top_questions": [
    {"question": "What wire rope for crane?", "count": 15},
    {"question": "Price for mining rope?", "count": 12}
  ],
  "top_products": [
    {"product": "6x36 IWRC", "count": 45},
    {"product": "6x19 FC", "count": 32}
  ],
  "conversations_by_day": [
    {"date": "2024-01-01", "count": 5},
    {"date": "2024-01-02", "count": 8}
  ],
  "satisfaction_score": 4.5,
  "escalation_rate": 12.5
}
```

---

## Authentication API

### Register
```bash
POST /auth/register
Content-Type: application/json

{
  "email": "admin@orion.com",
  "password": "secure-password",
  "full_name": "Admin User"
}
```

### Login
```bash
POST /auth/login
Content-Type: application/json

{
  "email": "admin@orion.com",
  "password": "secure-password"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "admin@orion.com",
    "full_name": "Admin User",
    "role": "admin"
  }
}
```

### Get Current User
```bash
GET /auth/me
Authorization: Bearer <token>
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message here"
}
```

### Common Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `500` - Internal Server Error

---

## Rate Limiting

Currently no rate limiting is implemented. For production, consider implementing:
- Per-IP rate limiting
- Per-user rate limiting
- Request size limits

---

## WebSocket Support (Future)

Real-time chat updates will be available via WebSocket:

```bash
WS /ws/chat/{session_id}
```
