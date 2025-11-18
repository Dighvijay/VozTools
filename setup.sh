#!/bin/bash

#
# DubTrim VAD Setup Script
# Automated installation of dependencies
#

set -e

echo "========================================"
echo "DubTrim VAD - Setup"
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    echo "   Install from: https://www.python.org/downloads/"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo "✅ Found: $PYTHON_VERSION"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists"
    read -p "   Remove and recreate? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf venv
        python3 -m venv venv
        echo "✅ Virtual environment created"
    fi
else
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi
echo ""

# Activate and install
echo "Installing dependencies..."
source venv/bin/activate
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed"
else
    echo "❌ Installation failed"
    exit 1
fi
echo ""

# Test imports
echo "Testing installation..."
python -c "from ptsl import open_engine; print('✅ PyPTSL OK')"
python bridge/audio_bridge.py --help > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✅ Bridge OK"
else
    echo "❌ Bridge test failed"
fi
echo ""

echo "========================================"
echo "✅ Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Open Pro Tools with a session"
echo "2. Select audio region(s)"
echo "3. Run: source venv/bin/activate"
echo "4. Run: python dubtrim_auto.py"
echo ""
echo "See README.md for full documentation"
echo ""
