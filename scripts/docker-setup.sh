#!/bin/bash
# Docker setup script for AI UI Testing Automation System

set -e

echo "=========================================="
echo "🐳 Docker Setup for AI UI Testing System"
echo "=========================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    echo "Please install Docker from: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not installed"
    echo "Please install Docker Compose"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"

# Create necessary directories
echo ""
echo "📁 Creating directories..."
mkdir -p repositories reports screenshots videos
echo "✅ Directories created"

# Copy Docker config if it doesn't exist
if [ ! -f config.docker.yaml ]; then
    echo "⚠️  config.docker.yaml not found, using default config.yaml"
fi

# Build and start services
echo ""
echo "🔨 Building Docker images..."
docker-compose build

echo ""
echo "🚀 Starting Ollama service..."
docker-compose up -d ollama

# Wait for Ollama to be ready
echo ""
echo "⏳ Waiting for Ollama to be ready..."
timeout=60
elapsed=0
while [ $elapsed -lt $timeout ]; do
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "✅ Ollama is ready!"
        break
    fi
    echo "   Waiting... ($elapsed/$timeout seconds)"
    sleep 2
    elapsed=$((elapsed + 2))
done

if [ $elapsed -ge $timeout ]; then
    echo "⚠️  Ollama took longer than expected to start"
    echo "   You can check status with: docker-compose logs ollama"
fi

# Pull recommended model
echo ""
echo "📥 Pulling recommended AI model (this may take a while)..."
echo "   Model: deepseek-coder:6.7b"
docker-compose exec -T ollama ollama pull deepseek-coder:6.7b || {
    echo "⚠️  Could not pull model automatically"
    echo "   You can pull it manually with:"
    echo "   docker-compose exec ollama ollama pull deepseek-coder:6.7b"
}

echo ""
echo "=========================================="
echo "✅ Docker setup completed!"
echo "=========================================="
echo ""
echo "📝 Next steps:"
echo "   1. Verify Ollama is running:"
echo "      docker-compose ps"
echo ""
echo "   2. List available models:"
echo "      docker-compose exec ollama ollama list"
echo ""
echo "   3. Run a test:"
echo "      docker-compose run --rm app python main.py --repo <REPO_URL> --base-url <BASE_URL>"
echo ""
echo "   4. View logs:"
echo "      docker-compose logs -f app"
echo ""

