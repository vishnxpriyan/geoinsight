@echo off
echo ========================================================
echo Starting GeoInsight AI Backend (FastAPI on Port 8000)...
echo ========================================================
cd /d "%~dp0backend"
call "..\.venv\Scripts\activate.bat"
start "GeoInsight AI - Backend (Port 8000)" cmd /k "..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000"

echo.
echo ========================================================
echo Starting GeoInsight AI Frontend (Vite on Port 5173)...
echo ========================================================
cd /d "%~dp0frontend"
start "GeoInsight AI - Frontend (Port 5173)" cmd /k "npm run dev"

echo.
echo ========================================================
echo Both servers are launching!
echo Frontend: http://localhost:5173
echo Backend API Docs: http://127.0.0.1:8000/docs
echo ========================================================
pause
