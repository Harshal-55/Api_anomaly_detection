@echo off
echo 🚀 Starting Anomaly Detection API...
start cmd /k "uvicorn main:app --reload --port 8000"

timeout /t 5 >nul
echo 🚀 Starting Client API...
start cmd /k "uvicorn client_api:app --reload --port 9001"

echo ✅ Both APIs launched successfully!
pause
