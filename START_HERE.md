# 🚀 START HERE - Run Agentic-Ops Locally

## ⚡ Quick Start (3 Steps)

### Step 1: Start Docker Desktop

1. Open **Docker Desktop** application
2. Wait for the whale icon to show "Engine running" (1-2 minutes)
3. You'll see a green status indicator when ready

**Don't have Docker Desktop?**
- Download: https://www.docker.com/products/docker-desktop
- Install and restart your computer
- Start Docker Desktop

---

### Step 2: Run Setup Script

Double-click `start.bat` or open Command Prompt and run:

```cmd
cd C:\Users\Moshe\git\agentic-ops
start.bat
```

**What this does:**
- ✓ Checks Docker is running
- ✓ Creates `.env` file
- ✓ Starts 8 infrastructure services (PostgreSQL, Qdrant, RabbitMQ, etc.)
- ✓ Sets up Python environment
- ✓ Installs all dependencies

**IMPORTANT:** When prompted, edit `.env` and add your Anthropic API key:

```bash
# Open .env file and change this line:
ANTHROPIC_API_KEY=your-anthropic-api-key-here
# To your actual key from https://console.anthropic.com/
```

**Don't have an Anthropic API key?**
1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Go to "API Keys"
4. Click "Create Key"
5. Copy the key and paste it in `.env`

---

### Step 3: Start the Backend

Double-click `RUN_BACKEND.bat` or run:

```cmd
RUN_BACKEND.bat
```

**What this does:**
- ✓ Activates Python virtual environment
- ✓ Runs database migrations
- ✓ Starts FastAPI server on port 8000

**You'll see:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

---

## ✅ Verify It's Working

### Test 1: Open API Documentation
Open your browser: http://localhost:8000/docs

You should see the interactive API documentation!

### Test 2: Check System Health
Run the test script:

```powershell
# PowerShell
.\test_api.ps1
```

Or open browser: http://localhost:8000/api/v1/health

### Test 3: Create Your First Task

**Via Browser (Easiest):**
1. Go to http://localhost:8000/docs
2. Find `POST /api/v1/tasks`
3. Click "Try it out"
4. Paste this:
   ```json
   {
     "description": "List all Docker containers",
     "type": "devops"
   }
   ```
5. Click "Execute"

**Via PowerShell:**
```powershell
$body = @{
    description = "List all Docker containers"
    type = "devops"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8000/api/v1/tasks -Method Post -Body $body -ContentType "application/json"
```

---

## 🎛️ Management UIs

All services have web interfaces you can access:

| Service | URL | Username | Password |
|---------|-----|----------|----------|
| **API Docs** | http://localhost:8000/docs | - | - |
| **RabbitMQ** | http://localhost:15672 | guest | guest |
| **MinIO** | http://localhost:9001 | minioadmin | minioadmin |
| **Grafana** | http://localhost:3001 | admin | admin |
| **Prometheus** | http://localhost:9090 | - | - |

---

## 🛠️ Daily Usage

After the initial setup, each day:

1. **Start Docker Desktop** (wait for engine running)
2. **Start services**: `docker-compose up -d`
3. **Start backend**: `RUN_BACKEND.bat`
4. **Access API**: http://localhost:8000/docs

---

## 🚨 Common Issues & Solutions

### Issue: "Docker not running"

**Error:** `error during connect: open //./pipe/dockerDesktopLinuxEngine`

**Solution:**
1. Open Docker Desktop
2. Wait 1-2 minutes for it to fully start
3. Look for "Engine running" status
4. Try again

---

### Issue: "Port 8000 already in use"

**Solution 1:** Stop the other application using port 8000

**Solution 2:** Change the port
1. Edit `.env`
2. Change: `APP_PORT=8001`
3. Restart backend

---

### Issue: "ANTHROPIC_API_KEY required"

**Solution:**
1. Get key from https://console.anthropic.com/
2. Edit `.env` file
3. Add your key: `ANTHROPIC_API_KEY=sk-ant-...`
4. Restart backend: `RUN_BACKEND.bat`

---

### Issue: "Database connection failed"

**Solution:**
```cmd
# Stop everything
docker-compose down -v

# Start fresh
docker-compose up -d

# Wait 30 seconds
timeout /t 30

# Start backend
RUN_BACKEND.bat
```

---

### Issue: "Module not found" errors

**Solution:**
```cmd
cd backend
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

---

## 🛑 Stopping the System

### Stop Backend
Press `Ctrl+C` in the terminal running the backend

### Stop Infrastructure Services
```cmd
docker-compose down
```

### Stop Everything & Clean Up (Fresh Start)
```cmd
docker-compose down -v
# This removes all data! Use for troubleshooting only
```

---

## 📊 What's Running?

When you start the system, these services run:

| Service | Port | Purpose |
|---------|------|---------|
| FastAPI Backend | 8000 | Main API |
| PostgreSQL | 5432 | Database |
| Qdrant | 6333 | Vector DB (pattern learning) |
| RabbitMQ | 5672, 15672 | Message queue |
| MinIO | 9000, 9001 | S3-compatible storage |
| Vault | 8200 | Secrets management |
| Redis | 6379 | Caching |
| Prometheus | 9090 | Metrics |
| Grafana | 3001 | Dashboards |

---

## 🎯 Next Steps

Once everything is running:

### 1. Explore the API
- Interactive docs: http://localhost:8000/docs
- Create test tasks
- View task history
- Check system health

### 2. Read the Documentation
- **Architecture**: `docs/ARCHITECTURE.md`
- **Getting Started**: `docs/GETTING_STARTED.md`
- **Deployment**: `docs/DEPLOYMENT.md`

### 3. Try Example Workflows

**Example 1: Docker Task**
```json
{
  "description": "Build a Docker image from the current directory and tag it as myapp:latest",
  "type": "devops"
}
```

**Example 2: Kubernetes Task**
```json
{
  "description": "List all pods in the default namespace",
  "type": "devops"
}
```

**Example 3: IT Task**
```json
{
  "description": "Create a new Active Directory user named John Doe",
  "type": "it"
}
```

### 4. Monitor the System
- Check Grafana dashboards: http://localhost:3001
- View RabbitMQ queues: http://localhost:15672
- Monitor Prometheus metrics: http://localhost:9090

---

## 🎓 Understanding the System

**What happens when you create a task:**

1. **You send request** → "Deploy my app to production"
2. **Planner Agent** → Uses Claude Sonnet 4 to understand and plan
3. **Pattern Search** → Finds similar past tasks (if any)
4. **Execution Plan** → Creates step-by-step plan
5. **DevOps/IT Agent** → Executes using appropriate tools
6. **Validation** → Checks everything worked
7. **Result** → You get success or error with details

All with automatic snapshots for rollback if something fails!

---

## 📞 Need Help?

1. **Check logs**: Backend terminal shows all activity
2. **API errors**: Go to http://localhost:8000/docs and try the endpoints
3. **Service issues**: Run `docker-compose ps` to check service status
4. **Documentation**: Read files in the `docs/` folder

---

## ✨ You're All Set!

The Agentic-Ops system is now running on your machine. Start experimenting with natural language task automation!

**Quick Links:**
- 📖 API Docs: http://localhost:8000/docs
- 💚 Health Check: http://localhost:8000/api/v1/health
- 🐰 RabbitMQ: http://localhost:15672
- 📦 MinIO: http://localhost:9001
- 📊 Grafana: http://localhost:3001

Happy automating! 🚀
