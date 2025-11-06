# Agentic-Ops

An intelligent multi-agent orchestration system for DevOps and IT automation using LangGraph and Claude Sonnet 4.

## Overview

Agentic-Ops accepts natural language requests (e.g., "Deploy my app to production" or "Create 50 AD users") and executes them through specialized AI agents with automatic rollback, pattern learning, and comprehensive monitoring.

## Architecture

### Multi-Agent System (LangGraph)
- **Planner Agent**: Parse requests, decompose into subtasks, learn patterns
- **DevOps Agent**: Terraform, Kubernetes, Jenkins, Docker, Ansible, Helm, Git
- **IT Agent**: Active Directory, M365, LDAP, ServiceNow, email systems
- **Validation Agent**: Verify task completion and results
- **Debug Agent**: Monitor execution, handle errors, manage rollbacks

### Tech Stack
- **Orchestration**: LangGraph with PostgreSQL checkpointer
- **AI**: Claude Sonnet 4 (Anthropic)
- **Vector DB**: Qdrant for pattern learning
- **Database**: PostgreSQL
- **Message Queue**: RabbitMQ
- **Storage**: MinIO/S3
- **Secrets**: HashiCorp Vault
- **Backend**: FastAPI + Python 3.11+
- **Frontend**: React 18 + TypeScript + Tailwind CSS

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Node.js 18+
- Anthropic API key

### Setup

1. Clone and configure:
```bash
cd agentic-ops
cp .env.example .env
# Edit .env with your API keys and configuration
```

2. Start infrastructure:
```bash
docker-compose up -d
```

3. Start backend:
```bash
cd backend
pip install -r requirements.txt
python -m alembic upgrade head
uvicorn app.main:app --reload
```

4. Start frontend:
```bash
cd frontend
npm install
npm run dev
```

5. Access the UI at http://localhost:3000

## Features

- Natural language task creation via chat interface
- Visual workflow editor with drag-and-drop
- Intelligent pattern learning and reuse
- Automatic rollback on failures
- Real-time health monitoring
- Comprehensive audit logs
- Multi-tool integrations (DevOps & IT)

## Project Structure

```
agentic-ops/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── agents/    # LangGraph agents
│   │   ├── api/       # REST & WebSocket endpoints
│   │   ├── models/    # Database models
│   │   ├── services/  # Business logic
│   │   ├── tools/     # Tool integrations
│   │   └── core/      # Configuration
│   └── tests/
├── frontend/          # React frontend
│   └── src/
│       ├── components/
│       ├── pages/
│       └── services/
├── infrastructure/    # Docker, monitoring configs
└── docs/             # Documentation

```

## API Documentation

Once running, access:
- OpenAPI docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Development

### Run tests
```bash
cd backend
pytest

cd ../frontend
npm test
```

### Code formatting
```bash
# Backend
black backend/
ruff backend/

# Frontend
npm run lint
npm run format
```

## Deployment

See [docs/deployment.md](docs/deployment.md) for production deployment guide.

## License

MIT License - see LICENSE file for details.
