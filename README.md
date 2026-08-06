# Orion AI Sales & Support Assistant

A production-ready AI-powered chatbot for Orion Ropes that acts as a 24/7 AI Sales Engineer and Customer Support Assistant. Built with modern technologies and designed for scalability.

![Orion AI](https://img.shields.io/badge/AI-Powered-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green)
![Next.js](https://img.shields.io/badge/Next.js-14.2.15-black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
![Qdrant](https://img.shields.io/badge/Qdrant-Latest-red)

## 🌟 Features

### Core Capabilities
- **AI-Powered Chat**: Natural language conversations with customers
- **Product Recommendations**: Intelligent wire rope suggestions based on requirements
- **Technical Q&A**: Answer technical questions using RAG (Retrieval Augmented Generation)
- **Lead Generation**: Automatically capture and qualify sales leads
- **Document Management**: Upload and index PDFs, catalogues, datasheets
- **Conversation Memory**: Maintain context across multiple messages
- **Human Handoff**: Escalate complex conversations to sales team
- **Analytics Dashboard**: Track conversations, leads, and satisfaction metrics

### Technical Features
- **RAG Pipeline**: Advanced document processing with semantic search
- **Vector Database**: Qdrant for fast similarity search
- **Modern UI**: Glassmorphism design with smooth animations
- **Responsive**: Works on desktop, tablet, and mobile
- **Dark Mode**: Beautiful dark theme with gradient accents
- **Admin Panel**: Full-featured dashboard for management
- **API-First**: RESTful API with OpenAPI documentation
- **Docker Ready**: One-command deployment

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend                             │
│                   (Next.js + TypeScript)                     │
│                  Tailwind CSS + Framer Motion                │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ REST API
                         │
┌────────────────────────▼────────────────────────────────────┐
│                      FastAPI Backend                         │
│  ┌──────────────┬──────────────┬──────────────────────────┐ │
│  │  Chat API    │  Leads API   │  Documents API           │ │
│  └──────────────┴──────────────┴──────────────────────────┘ │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              RAG Pipeline Service                     │   │
│  │  Document Processing → Embedding → Vector Search    │   │
│  └──────────────────────────────────────────────────────┘   │
└──────┬─────────────────┬──────────────────┬────────────────┘
       │                 │                  │
       ▼                 ▼                  ▼
┌─────────────┐  ┌──────────────┐  ┌──────────────────┐
│ PostgreSQL  │  │   Qdrant     │  │  Gemini/OpenAI   │
│ (Metadata)  │  │  (Vectors)   │  │     (LLM)        │
└─────────────┘  └──────────────┘  └──────────────────┘
```

## 📋 Prerequisites

- **Docker & Docker Compose** (recommended)
- OR individually:
  - Python 3.11+
  - Node.js 20+
  - PostgreSQL 16+
  - Qdrant Vector Database
  - Google Gemini API Key (or OpenAI)

## 🚀 Quick Start (Docker)

### 1. Clone and Setup

```bash
cd orion-ai
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory:

```bash
# AI Configuration (Get from https://aistudio.google.com/app/apikey)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-pro
EMBEDDING_MODEL=models/embedding-001

# Security
SECRET_KEY=change-this-to-a-secure-random-string

# Debug mode
DEBUG=True
```

### 3. Start All Services

```bash
docker-compose up -d
```

This will start:
- **PostgreSQL** on port 5432
- **Qdrant** on port 6333
- **Backend API** on port 8000 (http://localhost:8000)
- **Frontend** on port 3000 (http://localhost:3000)

### 4. Access the Application

- **Chat Interface**: http://localhost:3000
- **Admin Panel**: http://localhost:3000/admin
- **API Documentation**: http://localhost:8000/docs
- **Qdrant Dashboard**: http://localhost:6333/dashboard

### 5. Create Admin User

```bash
# Register an admin user via API
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@orion.com",
    "password": "your-secure-password",
    "full_name": "Admin User"
  }'
```

## 🔧 Manual Setup (Without Docker)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your configuration

# Start PostgreSQL and Qdrant (if not using Docker)
# Then run the backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/chat` | POST | Send chat message |
| `/api/v1/chat/conversations` | GET | List conversations |
| `/api/v1/leads` | POST | Create lead |
| `/api/v1/leads` | GET | List leads |
| `/api/v1/documents/upload` | POST | Upload document |
| `/api/v1/documents` | GET | List documents |
| `/api/v1/analytics/summary` | GET | Get analytics |
| `/api/v1/auth/login` | POST | Login |
| `/api/v1/auth/register` | POST | Register |

## 📄 Document Management

### Supported Document Types
- PDF files (catalogues, datasheets, certificates)
- Word documents (.docx)
- Text files (.txt, .md)

### Upload Documents

Via Admin Panel:
1. Navigate to Admin → Documents
2. Click "Upload Document"
3. Select file and choose document type
4. Document is automatically indexed

Via API:
```bash
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@path/to/catalogue.pdf" \
  -F "document_type=catalogue" \
  -F "description=Wire rope catalogue 2024"
```

### Re-index Documents

```bash
# Re-index specific document
curl -X POST http://localhost:8000/api/v1/documents/{id}/reindex \
  -H "Authorization: Bearer YOUR_TOKEN"

# Re-index all documents
curl -X POST http://localhost:8000/api/v1/documents/reindex-all \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 🎨 Customization

### Chat Widget Embedding

To embed the chat widget on your website:

```html
<!-- Add to your HTML -->
<script src="https://your-domain.com/widget.js"></script>
<div id="orion-chat-widget"></div>
```

### Styling

The chat widget uses Tailwind CSS with glassmorphism design. Customize colors in:
- `frontend/tailwind.config.ts` - Theme colors
- `frontend/app/globals.css` - Global styles

### AI Model Configuration

Change the AI model in `.env`:
```bash
GEMINI_MODEL=gemini-2.5-pro  # or gemini-2.0-flash
# or use OpenAI
OPENAI_API_KEY=your_openai_key
```

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest
```

### Run with Coverage

```bash
pytest --cov=app --cov-report=html
```

## 📊 Monitoring & Analytics

The admin dashboard provides:
- Total conversations and messages
- Lead generation metrics
- Satisfaction scores
- Top questions asked
- Conversation trends
- Escalation rates

## 🔐 Security

- JWT-based authentication
- Password hashing with bcrypt
- CORS protection
- Input validation with Pydantic
- SQL injection prevention (SQLAlchemy)
- Environment variable management

## 🚀 Deployment

### Production Docker Build

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy
docker-compose -f docker-compose.prod.yml up -d
```

### Environment Variables for Production

```bash
DEBUG=False
SECRET_KEY=<strong-random-key>
CORS_ORIGINS=["https://your-domain.com"]
```

### Database Backups

```bash
# Backup PostgreSQL
docker exec orion-postgres pg_dump -U orion orion_ai > backup.sql

# Restore
cat backup.sql | docker exec -i orion-postgres psql -U orion -d orion_ai
```

## 🔮 Future Integrations

The architecture supports:
- **WhatsApp Cloud API** - Same backend, different channel
- **CRM Integration** - Salesforce, HubSpot, etc.
- **Email Notifications** - Automated lead follow-ups
- **n8n Workflows** - Custom automation
- **Multilingual Support** - Multiple languages
- **Voice Chat** - Speech-to-text and text-to-speech

## 📁 Project Structure

```
orion-ai/
├── backend/
│   ├── app/
│   │   ├── api/           # API routers
│   │   ├── core/          # Configuration, database
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   └── utils/         # Utilities
│   ├── tests/             # Unit tests
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app/               # Next.js pages
│   ├── components/        # React components
│   ├── lib/               # API client
│   ├── store/             # Zustand store
│   ├── types/             # TypeScript types
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is proprietary software for Orion Ropes.

## 🆘 Support

For technical support:
- Check API docs at `/docs`
- Review logs: `docker-compose logs -f`
- Contact: support@orionropes.com

## 🎯 Roadmap

- [ ] WhatsApp integration
- [ ] Voice chat support
- [ ] Image understanding
- [ ] Product comparison tool
- [ ] CRM integration
- [ ] Multilingual support
- [ ] Dealer portal
- [ ] Order tracking
- [ ] Advanced analytics
- [ ] A/B testing for responses

---

**Built with ❤️ for Orion Ropes**
