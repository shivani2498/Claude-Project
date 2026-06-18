#!/usr/bin/env bash
set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_ROOT"

echo "Starting FastAPI microservice on port 8000..."
uvicorn microservice.main:app --host 127.0.0.1 --port 8000 --reload &
UVICORN_PID=$!

sleep 2

echo "Starting Streamlit UI on port 8501..."
streamlit run ui/app.py --server.port 8501 --server.address 127.0.0.1 &
STREAMLIT_PID=$!

echo ""
echo "Services running:"
echo "  FastAPI:   http://127.0.0.1:8000/docs"
echo "  Streamlit: http://127.0.0.1:8501"
echo ""
echo "Press Ctrl+C to stop all services."

trap "kill $UVICORN_PID $STREAMLIT_PID 2>/dev/null; exit" INT TERM

wait
