@echo off
echo ========================================
echo VAPSI SYSTEM - OPTIMIZED SERVER RESTART
echo ========================================
echo.

echo [1/3] Stopping existing servers...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq FastAPI Backend*" 2>nul
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Flask Frontend*" 2>nul
timeout /t 2 /nobreak >nul

echo [2/3] Starting FastAPI Backend (optimized)...
cd Backend
start "FastAPI Backend" python -m uvicorn serve_pairs:app --host 127.0.0.1 --port 8000 --workers 1 --timeout-keep-alive 30 --limit-concurrency 100
cd ..

timeout /t 3 /nobreak >nul

echo [3/3] Starting Flask Frontend (optimized)...
cd Frontend\VAPSI
start "Flask Frontend" python app.py
cd ..\..

timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo SERVERS RESTARTED WITH OPTIMIZATIONS
echo ========================================
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5000
echo.
echo Optimizations applied:
echo   - Database connection pooling
echo   - HTTP connection pooling
echo   - Threaded Flask server
echo   - Timeout configurations
echo.
pause

