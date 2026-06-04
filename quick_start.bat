@echo off
echo ⚡ NeuralCode Quick Start (Minimal Dependencies)
echo.

echo 📦 Installing minimal requirements...
cd backend
pip install -r requirements_minimal.txt

echo.
echo 🚀 Starting NeuralCode Backend...
start "NeuralCode Backend" cmd /k "python run.py"

echo.
echo 🎨 Starting Frontend...
cd ../frontend
start "NeuralCode Frontend" cmd /k "npm run dev"

echo.
echo 🌐 Opening NeuralCode...
timeout /t 8 /nobreak > nul
start http://localhost:5173

echo.
echo ✅ NeuralCode is running with core features!
echo 📍 App: http://localhost:5173
echo 📊 API: http://localhost:8000/docs
echo.
echo 💡 To install full features (Docker, AI models), run:
echo    pip install -r requirements.txt
echo.
pause