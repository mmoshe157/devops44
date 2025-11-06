# Quick Start Guide - Windows

## Prerequisites

1. **Docker Desktop** must be installed and running
   - Download from: https://www.docker.com/products/docker-desktop
   - After installation, start Docker Desktop and wait for it to fully load
   - Check it's running: Open Docker Desktop and look for "Engine running" status

2. **Python 3.11+**
   - Check: `python --version`
   - Download from: https://www.python.org/downloads/

3. **API Keys**
   - Anthropic API Key (required): https://console.anthropic.com/
   - OpenAI API Key (optional, for pattern learning): https://platform.openai.com/

## Step-by-Step Setup

### Step 1: Start Docker Desktop

1. Open Docker Desktop application
2. Wait for "Engine running" status (bottom left corner)
3. This may take 1-2 minutes on first start

### Step 2: Run Initial Setup

Double-click `start.bat` or run in Command Prompt:

```cmd
start.bat
```

This will:
- Check if Docker is running
- Create `.env` file from template
- Start all infrastructure services (PostgreSQL, Qdrant, RabbitMQ, MinIO, etc.)
- Create Python virtual environment
- Install all dependencies

**Important**: When prompted, edit `.env` file and add your API keys:

```bash
ANTHROPIC_API_KEY=your-anthropic-key-here
OPENAI_API_KEY=your-openai-key-here
```

### Step 3: Start the Backend

Double-click `RUN_BACKEND.bat` or run:

```cmd
RUN_BACKEND.bat
```

This will:
- Activate Python virtual environment
- Run database migrations
- Start the FastAPI server on port 8000

### Step 4: Verify Everything is Working

Open your browser and go to:

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/v1/health

You should see the API documentation and a healthy system status!

## Management UIs

Access these in your browser:

- **RabbitMQ Management**: http://localhost:15672
  - Username: `guest`
  - Password: `guest`

- **MinIO Console**: http://localhost:9001
  - Username: `minioadmin`
  - Password: `minioadmin`

- **Grafana Dashboards**: http://localhost:3001
  - Username: `admin`
  - Password: `admin`

- **Prometheus Metrics**: http://localhost:9090

## Test the API

### Option 1: Using the API Docs (Easiest)

1. Go to http://localhost:8000/docs
2. Expand `POST /api/v1/tasks`
3. Click "Try it out"
4. Enter request body:
   ```json
   {
     "description": "List all Docker containers",
     "type": "devops"
   }
   ```
5. Click "Execute"

### Option 2: Using PowerShell

Open PowerShell and run:

```powershell
# Test health
Invoke-RestMethod -Uri http://localhost:8000/api/v1/health

# Create a task
$body = @{
    description = "List all Docker containers"
    type = "devops"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8000/api/v1/tasks -Method Post -Body $body -ContentType "application/json"
```

### Option 3: Using curl

If you have curl installed (Windows 10+):

```cmd
curl http://localhost:8000/api/v1/health

curl -X POST http://localhost:8000/api/v1/tasks ^
  -H "Content-Type: application/json" ^
  -d "{\"description\":\"List all Docker containers\",\"type\":\"devops\"}"
```

## Troubleshooting

### Docker not running

**Error**: "error during connect: open //./pipe/dockerDesktopLinuxEngine"

**Solution**:
1. Open Docker Desktop
2. Wait for it to fully start (1-2 minutes)
3. Look for "Engine running" status
4. Run `start.bat` again

### Port already in use

**Error**: "Port 8000 is already allocated"

**Solution**:
1. Stop any other applications using port 8000
2. Or change the port in `.env`: `APP_PORT=8001`
3. Restart the backend

### Python not found

**Error**: "'python' is not recognized"

**Solution**:
1. Install Python from https://www.python.org/downloads/
2. During installation, check "Add Python to PATH"
3. Restart Command Prompt

### Missing API keys

**Error**: "ANTHROPIC_API_KEY is required"

**Solution**:
1. Get API key from https://console.anthropic.com/
2. Edit `.env` file in the project root
3. Add: `ANTHROPIC_API_KEY=your-key-here`
4. Restart the backend

### Database connection error

**Solution**:
```cmd
# Stop all services
docker-compose down -v

# Start again
docker-compose up -d

# Wait 30 seconds, then start backend
RUN_BACKEND.bat
```

## Stopping the System

### Stop Backend
- Press `Ctrl+C` in the terminal running the backend

### Stop Infrastructure
```cmd
docker-compose down
```

### Stop Everything and Clean Up
```cmd
docker-compose down -v
```

## Daily Usage

After initial setup, to start the system each day:

1. **Start Docker Desktop** (wait for it to load)
2. **Run**: `docker-compose up -d` (in project folder)
3. **Run**: `RUN_BACKEND.bat`
4. **Access**: http://localhost:8000/docs

That's it! 🚀

## Next Steps

Once the backend is running:

1. Explore the API at http://localhost:8000/docs
2. Create test tasks through the API
3. Monitor system health
4. Check the comprehensive documentation in `docs/` folder

## Need Help?

- Check `docs/GETTING_STARTED.md` for detailed setup
- Review `docs/ARCHITECTURE.md` to understand the system
- See `docs/IMPLEMENTATION_SUMMARY.md` for feature details
