#!/usr/bin/env bash
set -e
cd /workspace

echo "Installing frontend dependencies..."
cd frontend
npm install

echo
echo "Python environment:"
python --version

echo
echo "Frontend dependencies installed."
echo "Run:"
echo "  cd /workspace/frontend && npm run dev -- --host 0.0.0.0"
echo
echo "Backend:"
echo "  cd /workspace/backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
