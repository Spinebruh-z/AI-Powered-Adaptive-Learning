#!/bin/bash

echo "========================================"
echo "AI-Powered Adaptive Math Learning App"
echo "Setup Script"
echo "========================================"
echo ""

echo "Step 1: Activating virtual environment..."
source cbtmcq/bin/activate

echo ""
echo "Step 2: Upgrading pip..."
python -m pip install --upgrade pip

echo ""
echo "Step 3: Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "To run the application:"
echo "  1. Activate the virtual environment:"
echo "     source cbtmcq/bin/activate"
echo ""
echo "  2. Run the app:"
echo "     streamlit run app.py"
echo ""
echo "  3. Get your Gemini API key from:"
echo "     https://makersuite.google.com/app/apikey"
echo ""
echo "========================================"
