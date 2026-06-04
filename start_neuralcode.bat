@echo off
echo ⚡ NeuralCode - AI-Powered Development Platform
echo.
echo Starting both Backend and Frontend...
echo.

start "NeuralCode Backend" cmd /k "cd backend && python run.py"
timeout /t 3 /nobreak > nul
start "NeuralCode Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo 🌐 Opening NeuralCode in your browser...
timeout /t 8 /nobreak > nul
start http://localhost:5173

echo.
echo ✅ NeuralCode is now running!
echo 📍 Frontend: http://localhost:5173
echo 📍 Backend: http://localhost:8000
echo 📊 API Docs: http://localhost:8000/docs
echo.
pause