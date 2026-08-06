# Orion AI - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Set Up Environment
```bash
cd orion-ai
cp backend/.env.example .env
```

### Step 2: Add Your Gemini API Key
Edit `.env` and add:
```bash
GEMINI_API_KEY=your_actual_gemini_api_key
```

Get your API key from: https://aistudio.google.com/app/apikey

### Step 3: Start with Docker
```bash
docker-compose up -d
```

### Step 4: Create Admin Account
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@orion.com",
    "password": "admin123",
    "full_name": "Admin User"
  }'
```

### Step 5: Access the App
- **Chat Interface**: http://localhost:3000
- **Admin Panel**: http://localhost:3000/admin
- **API Docs**: http://localhost:8000/docs

Login with: `admin@orion.com` / `admin123`

---

## 📝 Upload Your First Document

1. Go to Admin Panel → Documents
2. Click "Upload Document"
3. Select a PDF (catalogue, datasheet, etc.)
4. Wait for indexing to complete
5. Test the chat with questions about the document!

---

## 💬 Test the Chat

Try these example conversations:

### Product Inquiry
```
User: "I need wire ropes for a tower crane"
AI: Recommends products, asks for specifications
```

### Technical Question
```
User: "What's the difference between IWRC and fiber core?"
AI: Explains technical differences with sources
```

### Download Request
```
User: "Send me the crane rope catalogue"
AI: Provides download link if available
```

### Quote Request
```
User: "I need a quote for 500m of mining rope"
AI: Collects lead information, creates sales lead
```

---

## 🔧 Without Docker (Manual Setup)

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Database (PostgreSQL)
```bash
# Install PostgreSQL locally
createdb orion_ai
# Update DATABASE_URL in backend/.env
```

### Vector DB (Qdrant)
```bash
# Install Qdrant locally or use Docker
docker run -p 6333:6333 qdrant/qdrant
```

---

## 📊 View Analytics

After some conversations:
1. Go to Admin Panel → Dashboard
2. View:
   - Total conversations
   - Lead generation
   - Satisfaction scores
   - Top questions
   - Conversation trends

---

## 🎯 Common Tasks

### Add More Documents
```bash
# Via Admin UI
Admin Panel → Documents → Upload

# Via API
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@document.pdf" \
  -F "document_type=catalogue"
```

### Re-index All Documents
```bash
curl -X POST http://localhost:8000/api/v1/documents/reindex-all \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### View All Leads
```bash
curl http://localhost:8000/api/v1/leads \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Export Conversations
```bash
curl http://localhost:8000/api/v1/chat/conversations \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 🐛 Troubleshooting

### Chat not responding?
```bash
# Check backend logs
docker-compose logs -f backend

# Verify API key is set
cat .env | grep GEMINI_API_KEY
```

### Can't upload documents?
```bash
# Check uploads directory exists
ls -la backend/uploads/

# Create if missing
mkdir -p backend/uploads
```

### Database connection error?
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Restart if needed
docker-compose restart postgres
```

### Frontend not loading?
```bash
# Check if backend is accessible
curl http://localhost:8000/health

# Check frontend logs
docker-compose logs -f frontend
```

---

## 📚 Learn More

- **API Documentation**: http://localhost:8000/docs
- **Development Guide**: See `docs/DEVELOPMENT.md`
- **API Reference**: See `docs/API.md`
- **Project Overview**: See `docs/PROJECT_SUMMARY.md`

---

## 🆘 Need Help?

1. Check logs: `docker-compose logs -f`
2. Review API docs: http://localhost:8000/docs
3. Read development guide
4. Check Qdrant dashboard: http://localhost:6333/dashboard

---

## ✅ Success Checklist

- [ ] Docker services running
- [ ] Admin account created
- [ ] Can access frontend
- [ ] Can access admin panel
- [ ] Uploaded first document
- [ ] Tested chat conversation
- [ ] Viewed analytics dashboard

---

**Ready to go!** 🎉

The Orion AI Assistant is now running and ready to help your customers 24/7.
