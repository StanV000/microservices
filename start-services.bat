@echo off
if not exist ".\venv" (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

pip install -r requirements.txt

echo Starting services...

cd services

start cmd /k python -m uvicorn event_service:app --port 8000

start cmd /k python -m uvicorn booking_service:app --port 8002

start cmd /k python -m uvicorn payment_service:app --port 8003

start cmd /k python -m uvicorn notification_service:app --port 8004

start cmd /k python -m uvicorn log_service:app --port 8005

cd ..

start cmd /k python -m uvicorn main:app --port 8080

echo Services started
