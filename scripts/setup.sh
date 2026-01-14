#!/usr/bin/env bash
set -e

echo "🔧 Setting up project dependencies..."

RM_PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RM_PROJECT_ROOT"

# -------------------------
# Docker command (with sudo fallback)
# -------------------------
if command -v docker >/dev/null 2>&1; then
  if docker info >/dev/null 2>&1; then
    DOCKER="docker"
  else
    echo "🔐 Docker requires sudo"
    DOCKER="sudo docker"
  fi
else
  echo "❌ Docker is not installed."
  echo "👉 Install Docker first: https://docs.docker.com/get-docker/"
  exit 1
fi

# -------------------------
# Check Docker running
# -------------------------
if ! $DOCKER info >/dev/null 2>&1; then
  echo "❌ Docker is installed but not running."
  exit 1
fi

# -------------------------
# Check Docker Compose (v2)
# -------------------------
if ! $DOCKER compose version >/dev/null 2>&1; then
  echo "❌ Docker Compose (v2) not available."
  exit 1
fi

echo "✅ Docker & Docker Compose OK"

# -------------------------
# Python venv
# -------------------------
if [ ! -d ".venv" ]; then
  echo "🐍 Creating Python virtual environment..."

  if ! python3 -m venv .venv; then
    echo "❌ Failed to create virtual environment."
    echo "👉 On Ubuntu/Debian run: sudo apt install python3-venv"
    exit 1
  fi
else
  echo "🐍 Python virtual environment already exists"
fi

# Activate venv
if [ ! -f ".venv/bin/activate" ]; then
  echo "❌ Virtual environment activation script not found."
  exit 1
fi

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
# Pull Docker images
# -------------------------
echo "🐳 Pulling Docker images..."
$DOCKER compose pull

echo ""
echo "✅ Setup completed successfully!"
echo "👉 Activate venv with: source .venv/bin/activate"
