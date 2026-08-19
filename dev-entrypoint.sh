#!/usr/bin/env bash
set -e

echo "=============================================="
echo " AI Fighting Bots Development Environment"
echo "=============================================="
echo
echo "Ubuntu:       $(. /etc/os-release && echo "$PRETTY_NAME")"
echo "Python:       $(python --version)"
echo "Node:         $(node --version)"
echo "npm:          $(npm --version)"
echo "Working dir:  $(pwd)"
echo
echo "Workspace: /workspace"
echo
echo "Useful commands:"
echo "  cd frontend && npm install"
echo "  cd frontend && npm run dev -- --host 0.0.0.0"
echo "  cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo
echo "Container is ready."
echo

exec bash
