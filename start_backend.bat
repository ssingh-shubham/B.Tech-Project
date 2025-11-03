@echo off
cd Backend
start "FastAPI Backend" python -m uvicorn serve_pairs:app --host 0.0.0.0 --port 8000
cd ..

