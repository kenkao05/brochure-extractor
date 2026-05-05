#!/bin/bash

cd "$(dirname "$0")"

if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 not found. Please install Python 3.10 or higher."
    exit 1
fi

if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

if [ ! -f ".venv/lib/python3.*/site-packages/flask/__init__.py" ]; then
    echo "Installing requirements..."
    .venv/bin/pip install -r requirements.txt
fi

echo "Starting Brochure Extractor at http://localhost:5000"
.venv/bin/python app.py