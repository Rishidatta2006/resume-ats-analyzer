#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv .venv
fi

echo "Installing dependencies..."
.venv/bin/pip install -r requirements.txt

if ! .venv/bin/python -m spacy info en_core_web_sm >/dev/null 2>&1; then
  echo "Downloading spaCy language model (en_core_web_sm)..."
  .venv/bin/python -m spacy download en_core_web_sm
fi

mkdir -p uploads instance

if [ ! -f ".env" ]; then
  echo "Creating .env from .env.example..."
  cp .env.example .env
  echo "IMPORTANT: Edit .env and set a secure SECRET_KEY before deploying."
fi

echo ""
echo "Starting Resume Analyzer..."
echo "Open http://127.0.0.1:5000 in your browser"
echo ""

.venv/bin/python run.py
