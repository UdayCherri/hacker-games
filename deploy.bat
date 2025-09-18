@echo off
REM HackerTroupe CTF Platform Deployment Script for Windows

echo 🚀 Starting HackerTroupe CTF Platform deployment...

REM Check if Docker is installed
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed. Please install Docker Desktop first.
    pause
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose is not installed. Please install Docker Compose first.
    pause
    exit /b 1
)

REM Create environment file if it doesn't exist
if not exist .env (
    echo 📝 Creating environment file...
    copy .env.example .env
    echo ✅ Environment file created. Please review .env file before continuing.
    echo ⚠️  Make sure to change default passwords and settings!
)

REM Create uploads directory
if not exist app\static\uploads mkdir app\static\uploads

REM Pull latest images
echo 📦 Pulling Docker images...
docker-compose pull

REM Build and start services
echo 🏗️  Building and starting services...
docker-compose up -d

REM Wait for database to be ready
echo ⏳ Waiting for database to be ready...
timeout /t 10 /nobreak >nul

REM Check service status
echo 🔍 Checking service status...
docker-compose ps

REM Display access information
echo.
echo 🎉 HackerTroupe CTF Platform deployed successfully!
echo.
echo 📍 Access Information:
echo    Web Interface: http://localhost
echo    Admin Login: admin / admin123
echo.
echo ⚠️  IMPORTANT SECURITY STEPS:
echo    1. Change the admin password immediately
echo    2. Review the .env file settings
echo    3. Set up SSL certificates for production
echo.
echo 📊 View logs: docker-compose logs -f
echo 🛑 Stop platform: docker-compose down
echo.

REM Test platform accessibility
echo 🔍 Testing platform accessibility...
timeout /t 5 /nobreak >nul
curl -f http://localhost >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Platform is accessible at http://localhost
) else (
    echo ❌ Platform may not be ready yet. Check logs with: docker-compose logs
)

pause