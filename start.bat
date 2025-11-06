@echo off
echo ========================================
echo   Agentic-Ops Local Setup
echo ========================================
echo.

REM Check if Docker is running
docker ps >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker Desktop is not running!
    echo.
    echo Please start Docker Desktop and wait for it to fully start.
    echo Then run this script again.
    echo.
    pause
    exit /b 1
)

echo [1/5] Docker is running... ✓
echo.

REM Check if .env exists
if not exist .env (
    echo [2/5] Creating .env file from template...
    copy .env.example .env
    echo.
    echo [IMPORTANT] Please edit .env and add your API keys:
    echo   - ANTHROPIC_API_KEY=your-key-here
    echo   - OPENAI_API_KEY=your-key-here (optional)
    echo.
    echo Press any key after you've added your API keys...
    pause >nul
) else (
    echo [2/5] .env file exists... ✓
)
echo.

REM Start infrastructure services
echo [3/5] Starting infrastructure services (PostgreSQL, Qdrant, RabbitMQ, MinIO, etc.)...
echo This may take a few minutes on first run...
docker-compose up -d

if %errorlevel% neq 0 (
    echo [ERROR] Failed to start Docker services!
    pause
    exit /b 1
)

echo.
echo [4/5] Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Check if Python venv exists
if not exist backend\venv (
    echo.
    echo [5/5] Setting up Python environment...
    echo This will take a few minutes...
    cd backend
    python -m venv venv
    call venv\Scripts\activate
    pip install --upgrade pip
    pip install -r requirements.txt
    cd ..
) else (
    echo [5/5] Python environment exists... ✓
)

echo.
echo ========================================
echo   Setup Complete! ✓
echo ========================================
echo.
echo Services running:
docker-compose ps
echo.
echo ========================================
echo   Next Steps:
echo ========================================
echo.
echo 1. Run database migrations:
echo    cd backend
echo    venv\Scripts\activate
echo    alembic upgrade head
echo.
echo 2. Start the API server:
echo    uvicorn app.main:app --reload
echo.
echo 3. Access the API:
echo    http://localhost:8000/docs
echo.
echo Management UIs:
echo   - RabbitMQ: http://localhost:15672 (guest/guest)
echo   - MinIO: http://localhost:9001 (minioadmin/minioadmin)
echo   - Grafana: http://localhost:3001 (admin/admin)
echo   - Prometheus: http://localhost:9090
echo.
pause
