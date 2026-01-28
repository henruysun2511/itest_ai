#!/bin/bash

# Script chạy Face Recognition API

echo "Creating virtual environment..."
python3 -m venv venv

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "Starting Face Recognition API..."
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
