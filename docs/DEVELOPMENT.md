# Orion AI - Development Guide

## Development Workflow

### Prerequisites
```bash
# Install Python 3.11+
python --version

# Install Node.js 20+
node --version

# Install Docker (optional but recommended)
docker --version
docker-compose --version
```

### Initial Setup

1. **Clone and navigate to project**
```bash
cd orion-ai
```

2. **Set up environment variables**
```bash
# Backend
cd backend
cp .env.example .env
# Edit .env with your API keys

# Frontend (uses defaults for development)
cd ../frontend
```

3. **Start infrastructure (Docker)**
```bash
docker-compose up -d postgres qdrant
```

4. **Start backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

5. **Start frontend**
```bash
cd frontend
npm install
npm run dev
```

6. **Seed database (optional)**
```bash
cd backend
python scripts/seed.py
```

### Access Points
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Qdrant: http://localhost:6333/dashboard

---

## Adding New Features

### Backend: New API Endpoint

1. **Create schema** in `app/schemas/schemas.py`
```python
class NewFeatureCreate(BaseModel):
    name: str
    description: str
```

2. **Create model** in `app/models/models.py`
```python
class NewFeature(Base):
    __tablename__ = "new_features"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
```

3. **Create router** in `app/api/new_feature.py`
```python
from fastapi import APIRouter, Depends
router = APIRouter(prefix="/new-feature", tags=["New Feature"])

@router.post("")
async def create_feature(data: NewFeatureCreate, db: AsyncSession = Depends(get_db)):
    # Implementation
    pass
```

4. **Register router** in `app/main.py`
```python
from app.api import new_feature
app.include_router(new_feature.router, prefix=settings.API_PREFIX)
```

### Frontend: New Component

1. **Create component** in `components/`
```typescript
// components/NewComponent.tsx
'use client';

export default function NewComponent() {
  return <div>New Component</div>;
}
```

2. **Add to page** or use in other components

3. **Add API client method** in `lib/api.ts` if needed

---

## Testing

### Backend Tests
```bash
cd backend
pytest
pytest --cov=app --cov-report=html
pytest tests/test_specific.py::TestClass::test_method -v
```

### Frontend Tests (Future)
```bash
cd frontend
npm test
```

### Manual Testing
1. Use Swagger UI at http://localhost:8000/docs
2. Test chat flow through frontend
3. Upload documents and verify indexing
4. Check admin dashboard analytics

---

## Database Migrations

### Using Alembic (if configured)
```bash
cd backend

# Create migration
alembic revision --autogenerate -m "description"

# Apply migration
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Manual (current setup)
Tables are auto-created on startup via SQLAlchemy. For production, use proper migrations.

---

## Debugging

### Backend Logs
```bash
# Docker
docker-compose logs -f backend

# Local
# Logs appear in terminal where uvicorn is running
```

### Frontend Logs
```bash
# Browser DevTools Console
# Network tab for API calls
```

### Database Inspection
```bash
# Connect to PostgreSQL
docker exec -it orion-postgres psql -U orion -d orion_ai

# List tables
\dt

# Query example
SELECT * FROM conversations ORDER BY created_at DESC LIMIT 10;
```

### Qdrant Inspection
- Dashboard: http://localhost:6333/dashboard
- API: http://localhost:6333/collections

---

## Performance Optimization

### Backend
- Use connection pooling (already configured)
- Implement caching for frequent queries
- Optimize RAG pipeline chunk sizes
- Use async operations throughout

### Frontend
- Lazy load components
- Optimize images
- Use React.memo for expensive components
- Implement virtual scrolling for long lists

### Database
- Add indexes on frequently queried columns
- Use EXPLAIN ANALYZE for slow queries
- Implement proper pagination

---

## Deployment Checklist

### Pre-deployment
- [ ] Set DEBUG=False
- [ ] Change SECRET_KEY to strong random value
- [ ] Configure CORS_ORIGINS for production domain
- [ ] Set up proper database backups
- [ ] Configure logging (structured logs, log rotation)
- [ ] Set up monitoring (health checks, metrics)
- [ ] Configure rate limiting
- [ ] Set up SSL/HTTPS
- [ ] Test all API endpoints
- [ ] Load test the application

### Production Environment
```bash
DEBUG=False
SECRET_KEY=<strong-random-key>
CORS_ORIGINS=["https://your-domain.com"]
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db
QDRANT_HOST=your-qdrant-host
GEMINI_API_KEY=your-production-key
```

---

## Troubleshooting

### "Connection refused" errors
- Check if PostgreSQL/Qdrant are running: `docker-compose ps`
- Verify connection strings in .env

### "Module not found" errors
- Activate virtual environment
- Run `pip install -r requirements.txt`
- For frontend: `npm install`

### Chat not responding
- Check GEMINI_API_KEY is set correctly
- Verify Qdrant is accessible
- Check backend logs for errors

### Documents not indexing
- Verify file format is supported (.pdf, .txt, .docx, .md)
- Check file permissions
- Review backend logs for processing errors

### Frontend build fails
- Clear node_modules: `rm -rf node_modules && npm install`
- Clear Next.js cache: `rm -rf .next`
- Check TypeScript errors: `npm run lint`

---

## Code Style

### Backend (Python)
- Follow PEP 8
- Use type hints
- Write docstrings
- Keep functions small and focused

### Frontend (TypeScript/React)
- Use TypeScript strict mode
- Follow React best practices
- Use functional components with hooks
- Keep components small and reusable

---

## Security Best Practices

1. **Never commit secrets** - Use .env files
2. **Validate all inputs** - Use Pydantic schemas
3. **Use parameterized queries** - SQLAlchemy handles this
4. **Implement authentication** - JWT tokens
5. **Enable CORS properly** - Restrict origins in production
6. **Keep dependencies updated** - Regular security audits
7. **Use HTTPS** - SSL/TLS in production
8. **Implement rate limiting** - Prevent abuse

---

## Resources

- FastAPI Docs: https://fastapi.tiangolo.com/
- Next.js Docs: https://nextjs.org/docs
- SQLAlchemy: https://docs.sqlalchemy.org/
- Qdrant: https://qdrant.tech/documentation/
- Google AI: https://ai.google.dev/

---

## Support

For issues or questions:
1. Check this guide
2. Review API docs at /docs
3. Check logs
4. Open an issue in the repository
