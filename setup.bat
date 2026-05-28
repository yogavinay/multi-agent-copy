@echo off
REM Setup script for CI/CD Healing Agent (Windows)

echo 🤖 Setting up CI/CD Healing Agent...

REM Check Python version
python --version
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.10+
    exit /b 1
)

REM Check Node version
node --version
if errorlevel 1 (
    echo ERROR: Node.js not found. Please install Node.js 18+
    exit /b 1
)

REM Setup backend
echo.
echo 📦 Setting up backend...
cd backend
if not exist .env (
    copy .env.example .env
    echo Created .env file. Please edit it and add your GITHUB_TOKEN.
) else (
    echo .env file already exists.
)

REM Create virtual environment
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM Install dependencies
echo Installing dependencies...
call venv\Scripts\activate
pip install -r requirements.txt
cd ..

REM Setup frontend
echo.
echo 📦 Setting up frontend...
cd frontend
call npm install
cd ..

echo.
echo ✅ Setup complete!
echo.
echo Next steps:
echo 1. Edit backend\.env and add your GITHUB_TOKEN
echo 2. Run backend: cd backend ^&^& uvicorn main:app --reload
echo 3. Run frontend: cd frontend ^&^& npm run dev
echo 4. Or use Docker: docker-compose up -d

