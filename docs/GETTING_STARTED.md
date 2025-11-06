# Getting Started with Agentic-Ops

## Prerequisites

Before you begin, ensure you have the following installed:

### Required
- **Docker & Docker Compose** (20.10+)
- **Python** (3.11+)
- **Node.js** (18+)
- **Git**

### API Keys Required
- **Anthropic API Key** - For Claude Sonnet 4 (get from https://console.anthropic.com/)
- **OpenAI API Key** (optional) - For embeddings (get from https://platform.openai.com/)

## Quick Start

### 1. Clone and Setup

```bash
cd agentic-ops
cp .env.example .env
```

### 2. Configure Environment

Edit `.env` and add your API keys:

```bash
# Required
ANTHROPIC_API_KEY=your-anthropic-key-here

# Optional (for pattern learning)
OPENAI_API_KEY=your-openai-key-here

# Generate a secure secret key
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
```

### 3. Start Infrastructure Services

```bash
docker-compose up -d
```

This starts:
- PostgreSQL (port 5432)
- Qdrant (port 6333)
- RabbitMQ (ports 5672, 15672)
- MinIO (ports 9000, 9001)
- Vault (port 8200)
- Redis (port 6379)
- Prometheus (port 9090)
- Grafana (port 3001)

Verify all services are running:
```bash
docker-compose ps
```

### 4. Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start the API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: http://localhost:8000

- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 5. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:3000

## Verify Installation

### Check API Health

```bash
curl http://localhost:8000/health
```

### Check Component Health

```bash
curl http://localhost:8000/api/v1/health
```

### Access Management UIs

- **API Documentation**: http://localhost:8000/docs
- **RabbitMQ Management**: http://localhost:15672 (guest/guest)
- **MinIO Console**: http://localhost:9001 (minioadmin/minioadmin)
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090

## First Task

Create your first task via API:

```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "description": "List all Docker containers",
    "type": "devops"
  }'
```

Or use the web UI at http://localhost:3000

## Common Issues

### Docker not running
```bash
# Start Docker daemon
sudo systemctl start docker  # Linux
# Or start Docker Desktop on Windows/Mac
```

### Port already in use
```bash
# Check what's using the port
lsof -i :8000  # Replace 8000 with your port

# Change port in .env file
APP_PORT=8001
```

### Database connection issues
```bash
# Reset database
docker-compose down -v
docker-compose up -d postgres
alembic upgrade head
```

### Python dependency issues
```bash
# Upgrade pip
pip install --upgrade pip

# Clear cache and reinstall
pip cache purge
pip install -r requirements.txt --force-reinstall
```

## Development Workflow

### Backend Development

```bash
# Run with auto-reload
uvicorn app.main:app --reload

# Run tests
pytest

# Format code
black .
ruff check .
```

### Frontend Development

```bash
# Development with HMR
npm run dev

# Build for production
npm run build

# Lint and format
npm run lint
npm run format
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Next Steps

- Read [ARCHITECTURE.md](./ARCHITECTURE.md) to understand the system design
- See [DEPLOYMENT.md](./DEPLOYMENT.md) for production deployment
- Check [FRONTEND_GUIDE.md](./FRONTEND_GUIDE.md) to complete the UI
- Review [API_EXAMPLES.md](./API_EXAMPLES.md) for API usage examples

## Support

For issues and questions:
- Check the documentation in `docs/`
- Review code comments in source files
- See examples in `docs/examples/`
