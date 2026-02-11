#!/bin/bash
# Deploy script for BINGO SKARAB AI

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "🚀 BINGO SKARAB AI - Deploy Script"
echo "=================================="

# Check if running from correct directory
if [ ! -f "$SCRIPT_DIR/docker-compose.yml" ]; then
    echo "❌ Error: docker-compose.yml not found in $SCRIPT_DIR"
    exit 1
fi

# Stop existing containers
echo "📦 Stopping existing containers..."
cd "$SCRIPT_DIR"
docker compose down 2>/dev/null || true

# Build image
echo "🔨 Building image..."
docker compose build --no-cache

# Start containers
echo "▶️  Starting containers..."
docker compose up -d

# Wait for health
echo "⏳ Waiting for container to be healthy..."
sleep 5

# Check status
if docker compose ps | grep -q "skarab-bingo-ai.*Up"; then
    echo "✅ Container is running"
    echo ""
    echo "📊 Endpoint: http://localhost:8600"
    echo "🔒 Proxy: https://150.165.37.54:8443/app/skarab-ai/"
    echo ""
    echo "📋 Logs:"
    docker compose logs skarab-ai | tail -20
else
    echo "❌ Container failed to start"
    docker compose logs skarab-ai
    exit 1
fi

echo ""
echo "✨ Deploy complete!"
echo "🔗 Live at: http://localhost:8600"
