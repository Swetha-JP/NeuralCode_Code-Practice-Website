@echo off
echo Starting NeuralCode Platform...
echo.

echo Checking Docker...
set DOCKER_PATH="C:\Program Files\Docker\Docker\resources\bin\docker.exe"
if exist %DOCKER_PATH% (
    echo Docker found - pulling required images...
    %DOCKER_PATH% pull python:3.9-slim >nul 2>&1
    %DOCKER_PATH% pull gcc:latest >nul 2>&1
    %DOCKER_PATH% pull openjdk:11-slim >nul 2>&1
    %DOCKER_PATH% pull node:16-slim >nul 2>&1
    %DOCKER_PATH% pull golang:alpine >nul 2>&1
    echo Docker setup complete - All languages supported!
) else (
    echo Docker not found - using fallback execution
)

echo.
echo Installing backend dependencies...
cd backend
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install backend dependencies
    pause
    exit /b 1
)

echo.
echo Installing frontend dependencies...
cd ..\frontend
call npm install
if %errorlevel% neq 0 (
    echo Failed to install frontend dependencies
    pause
    exit /b 1
)

echo.
echo Starting backend server...
cd ..\backend
start "Backend Server" cmd /k "python run.py"

echo.
echo Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo Starting frontend server...
cd ..\frontend
start "Frontend Server" cmd /k "npm run dev"

echo.
echo Both servers are starting...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo.
pause