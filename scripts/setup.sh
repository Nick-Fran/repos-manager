#!/usr/bin/env bash
set -e

echo "🔧 Setting up project dependencies..."

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_ROOT"

# -------------------------
# Check Docker
# -------------------------
if ! command -v docker >/dev/null 2>&1; then
  echo "❌ Docker is not installed."
  echo "👉 Install Docker first: https://docs.docker.com/get-docker/"
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "❌ Docker is installed but not running."
  exit 1
fi

# -------------------------
# Check Docker Compose
# -------------------------
if ! docker compose version >/dev/null 2>&1; then
  echo "❌ Docker Compose (v2) not available."
  exit 1
fi

echo "✅ Docker & Docker Compose OK"

# -------------------------
# Python venv
# -------------------------
if [ ! -d ".venv" ]; then
  echo "🐍 Creating Python virtual environment..."
  python3 -m venv .venv
else
  echo "🐍 Python virtual environment already exists"
fi

# Activate venv
source .venv/bin/activate

# -------------------------
# Python dependencies
# -------------------------
if [ -f requirements.txt ]; then
  echo "📦 Installing Python dependencies..."
  pip install --upgrade pip
  pip install -r requirements.txt
else
  echo "⚠️ requirements.txt not found, skipping"
fi

# -------------------------
# Environment file
# -------------------------
if [ ! -f .env ]; then
  if [ -f .env.example ]; then
    echo "📝 Creating .env from .env.example"
    cp .env.example .env
  else
    echo "⚠️ No .env.example found"
  fi
fi

# -------------------------
# Pull Docker images (Trivy etc.)
# -------------------------
echo "🐳 Pulling Docker images..."
docker compose pull

echo ""
echo "✅ Setup completed successfully!"
echo "👉 Activate venv with: source .venv/bin/activate"
