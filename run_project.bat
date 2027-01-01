@echo off
cd /d "%~dp0"
start "Route Planner Backend" cmd /k "cd backend && if not exist .venv python -m venv .venv && call .venv\Scripts\activate && python -m pip install -r requirements.txt && python -m uvicorn app:app --reload --host 127.0.0.1 --port 8000"
start "Route Planner Frontend" cmd /k "cd frontend && npm install && npm run dev"
echo Backend: http://127.0.0.1:8000/docs
echo Frontend: http://localhost:5173
