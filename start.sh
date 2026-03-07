#!/bin/bash

# Start the anomaly detection system

# Setup environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q -r requirements.txt

# Create logs directory if it doesn't exist
mkdir -p logs

echo "Starting anomaly detection system..."
echo ""

# Start services in background
echo "[1/3] Starting producer..."
python producer/producer.py &
PRODUCER_PID=$!

echo "[2/3] Starting consumer..."
python consumer/consumer.py &
CONSUMER_PID=$!

echo "[3/3] Starting API server..."
python backend/api.py &
API_PID=$!

echo ""
echo "System running!"
echo "API Server: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop"

# Wait for interrupt
trap "kill $PRODUCER_PID $CONSUMER_PID $API_PID; exit" SIGINT
wait
