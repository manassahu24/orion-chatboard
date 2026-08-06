#!/bin/bash
# Orion AI - Development Setup Script

echo "🚀 Setting up Orion AI Development Environment..."

# Check prerequisites
echo "📋 Checking prerequisites..."

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cat > .env << EOF
# Orion AI Environment Variables
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-pro
EMBEDDING_MODEL=models/embedding-001
SECRET_KEY=$(openssl rand -hex 32)
DEBUG=True
EOF
    echo "✅ Created .env file"
    echo "⚠️  Please update .env with your GEMINI_API_KEY"
fi

# Start infrastructure services
echo "🐳 Starting PostgreSQL and Qdrant..."
docker-compose up -d postgres qdrant

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if services are running
if docker-compose ps | grep -q "postgres.*healthy"; then
    echo "✅ PostgreSQL is ready"
else
    echo "⚠️  PostgreSQL is still starting..."
fi

if docker-compose ps | grep -q "qdrant.*healthy"; then
    echo "✅ Qdrant is ready"
else
    echo "⚠️  Qdrant is still starting..."
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update .env with your GEMINI_API_KEY"
echo "2. Start backend: cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload"
echo "3. Start frontend: cd frontend && npm install && npm run dev"
echo ""
echo "Or start everything with Docker:"
echo "  docker-compose up -d"
echo ""
echo "Access points:"
echo "  Frontend: http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo "  Qdrant Dashboard: http://localhost:6333/dashboard"
