#!/bin/bash

# LaceGen ETAM - Startup Script (Optimized)
# Launches backend (FastAPI) and frontend (Next.js)

echo "🎯 Starting LaceGen ETAM..."
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found. Creating one..."
    python3 -m venv venv
    echo "📦 Installing Python dependencies..."
    source venv/bin/activate
    pip install -q -r requirements.txt
    pip install -q python-multipart
else
    source venv/bin/activate
fi

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
    fi
    echo "✅ Stopped"
    exit 0
}

trap cleanup INT TERM

# Start Backend (FastAPI)
echo "🚀 Starting backend (FastAPI) on http://localhost:8000..."
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000 > /tmp/lacegen-backend.log 2>&1 &
BACKEND_PID=$!
sleep 3

# Check if backend started
if ! curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "❌ Backend failed to start. Check /tmp/lacegen-backend.log"
    cleanup
fi

echo "✅ Backend is running"

# Start Frontend (Next.js)
cd lace-motif/lace-motif-generator

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies (this may take a few minutes)..."
    npm install --legacy-peer-deps --silent
fi

echo "🚀 Starting frontend (Next.js) on http://localhost:3000..."
NEXT_PUBLIC_API_URL="http://localhost:8000" npm run dev > /tmp/lacegen-frontend.log 2>&1 &
FRONTEND_PID=$!
cd "$SCRIPT_DIR"

sleep 5

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ LaceGen ETAM is running!"
echo "   Backend:  http://localhost:8000"
echo "   Frontend: http://localhost:3000/generator"
echo ""
echo "📝 Logs:"
echo "   Backend:  tail -f /tmp/lacegen-backend.log"
echo "   Frontend: tail -f /tmp/lacegen-frontend.log"
echo ""
echo "Press Ctrl+C to stop all services"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Wait for user interrupt
wait
