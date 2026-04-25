#!/bin/bash
# Brain Tumor Detection - Setup & Installation Guide

echo "=====================================================
🧠 Brain Tumor Detection v2.0 - Setup Guide
====================================================="

# Check Python
echo -e "\n[1/5] Checking Python installation..."
python --version
if [ $? -ne 0 ]; then
    echo "❌ Python not found. Please install Python 3.8+"
    exit 1
fi
echo "✓ Python found"

# Create virtual environment
echo -e "\n[2/5] Creating virtual environment..."
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
echo "✓ Virtual environment created"

# Install dependencies
echo -e "\n[3/5] Installing dependencies..."
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create necessary folders
echo -e "\n[4/5] Creating directory structure..."
mkdir -p uploads
mkdir -p logs
mkdir -p static/css
mkdir -p static/js
mkdir -p templates
echo "✓ Directories created"

# Check for model
echo -e "\n[5/5] Checking for trained model..."
if [ -f "model.h5" ]; then
    echo "✓ Model found: model.h5"
    echo "  Status: PRODUCTION mode"
else
    echo "⚠ Model not found: model.h5"
    echo "  Status: Running in DEMO mode"
    echo "  To use production mode:"
    echo "    1. Train model using brain_tumor_detection.ipynb"
    echo "    2. Save as model.h5 in root directory"
fi

echo -e "\n====================================================="
echo "✓ Setup complete!"
echo -e "\n🚀 To start the server:\n"
echo "  1. Activate virtual environment:"
echo "     source venv/bin/activate  (Mac/Linux)"
echo "     venv\\Scripts\\activate  (Windows)"
echo ""
echo "  2. Run the application:"
echo "     python app.py"
echo ""  
echo "  3. Open browser:"
echo"     http://localhost:5000"
echo -e "\n====================================================="
