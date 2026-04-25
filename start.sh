#!/bin/bash
# Brain Tumor Classification - Linux/Mac Startup Script

echo ""
echo "========================================"
echo "Brain Tumor Classification AI System"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

echo "Python found!"
python3 --version
echo ""

# Install dependencies
echo "Installing dependencies..."
python3 -m pip install -r requirements.txt -q
if [ $? -ne 0 ]; then
    echo "WARNING: Some dependencies may not have installed properly"
fi

echo ""
echo "Starting application launcher..."
echo ""

# Run the launcher
python3 run.py

