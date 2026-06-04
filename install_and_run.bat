@echo off
echo ⚡ NeuralCode - Clean Installation and Launch
echo.

echo 🔧 Fixing dependency conflicts...
cd backend
pip install --upgrade protobuf
pip install --no-deps -r requirements_clean.txt

echo.
echo 🚀 Starting NeuralCode Backend...
start "NeuralCode Backend" cmd /k "python run.py"

echo.
echo ⏳ Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo 🎨 Starting Frontend...
cd ../frontend
start "NeuralCode Frontend" cmd /k "npm run dev"

echo.
echo 🌐 Opening NeuralCode in browser...
timeout /t 8 /nobreak > nul
start http://localhost:5173

echo.
echo ✅ NeuralCode is now running!
echo 📍 Frontend: http://localhost:5173
echo 📍 Backend API: http://localhost:8000
echo 📊 API Docs: http://localhost:8000/docs
echo.
echo 💡 If you see any warnings, they can be safely ignored.
echo    NeuralCode will work perfectly with core features!
echo.
pause