@echo off
echo ========================================
echo   Starting Agentic-Ops Backend
echo ========================================
echo.

cd backend

REM Check if venv exists
if not exist venv (
    echo [ERROR] Virtual environment not found!
    echo Please run start.bat first to set up the environment.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate

echo [1/3] Virtual environment activated... ✓
echo.

REM Check if migrations have been run
echo [2/3] Running database migrations...
alembic upgrade head

if %errorlevel% neq 0 (
    echo [WARNING] Migrations failed, but continuing...
)

echo.
echo [3/3] Starting FastAPI server...
echo.
echo ========================================
echo   API Server Running
echo ========================================
echo.
echo   API Documentation: http://localhost:8000/docs
echo   ReDoc: http://localhost:8000/redoc
echo   Health Check: http://localhost:8000/health
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
