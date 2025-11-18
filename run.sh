#!/bin/bash

#
# DubTrim VAD - Quick Run Script
# Activates venv and runs the automation
#

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found"
    echo "   Run: ./setup.sh"
    exit 1
fi

# Activate venv
source venv/bin/activate

# Run with all arguments passed through
python dubtrim_auto.py "$@"
