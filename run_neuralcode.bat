@echo off
echo ⚡ NeuralCode - Direct Launch (Skip Installation)
echo.

echo 🚀 Starting Backend Server...
cd backend
start "NeuralCode Backend" cmd /k "python run.py"

echo.
echo ⏳ Backend starting...
timeout /t 3 /nobreak > nul

echo 🎨 Starting Frontend...
cd ../frontend
start "NeuralCode Frontend" cmd /k "npm run dev"

echo.
echo 🌐 Opening NeuralCode...
timeout /t 6 /nobreak > nul
start http://localhost:5173

echo.
echo ✅ NeuralCode launched!
echo 📍 App: http://localhost:5173
echo 📍 API: http://localhost:8000
echo.
pause