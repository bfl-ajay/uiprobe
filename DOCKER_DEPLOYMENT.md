# 🐳 Docker Deployment Guide

Complete guide for deploying the AI UI Testing Automation System with Docker, including local AI models.

## 📋 Prerequisites

- Docker Engine 20.10+ or Docker Desktop
- Docker Compose 2.0+
- At least 8GB RAM (16GB+ recommended for larger models)
- 20GB+ free disk space for models

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

**Linux/macOS:**
```bash
chmod +x scripts/docker-setup.sh
./scripts/docker-setup.sh
```

**Windows (PowerShell):**
```powershell
.\scripts\docker-setup.ps1
```

### Option 2: Manual Setup

```bash
# 1. Build and start services
docker-compose up -d ollama

# 2. Wait for Ollama to be ready (30-60 seconds)
docker-compose logs -f ollama

# 3. Pull AI model
docker-compose exec ollama ollama pull deepseek-coder:6.7b

# 4. Run a test
docker-compose run --rm app python main.py \
  --repo https://github.com/user/repo.git \
  --base-url http://localhost:8000 \
  --config /app/config.docker.yaml
```

## 📁 Project Structure

```
MVP-V1-AMT/
├── Dockerfile                    # Main application container
├── Dockerfile.huggingface        # Alternative for HuggingFace
├── docker-compose.yml            # Main compose file (Ollama)
├── docker-compose.huggingface.yml # Alternative compose (HuggingFace)
├── config.docker.yaml            # Docker-optimized configuration
├── .dockerignore                 # Files excluded from build
└── scripts/
    ├── docker-setup.sh          # Linux/macOS setup script
    └── docker-setup.ps1          # Windows setup script
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│         Docker Network                  │
│                                         │
│  ┌──────────────┐    ┌──────────────┐ │
│  │   Ollama     │    │     App       │ │
│  │  (AI Model)  │◄───┤  (Testing)   │ │
│  │  :11434      │    │               │ │
│  └──────────────┘    └──────────────┘ │
│                                         │
│  Volumes:                               │
│  - ollama-data (models)                 │
│  - repositories (cloned repos)           │
│  - reports (generated reports)         │
└─────────────────────────────────────────┘
```

## 🔧 Configuration

### Using Docker Config

The system uses `config.docker.yaml` which is optimized for Docker:

```yaml
ai:
  provider: "ollama"
  model: "deepseek-coder:6.7b"
  base_url: "http://ollama:11434"  # Internal Docker network
```

### Mounting Custom Config

```bash
docker-compose run --rm app \
  -v $(pwd)/my-config.yaml:/app/config.yaml:ro \
  python main.py --repo <URL> --base-url <URL> --config /app/config.yaml
```

## 📦 Available Models

Pull models in the Ollama container:

```bash
# Recommended models
docker-compose exec ollama ollama pull deepseek-coder:6.7b
docker-compose exec ollama ollama pull codellama:13b
docker-compose exec ollama ollama pull starcoder:15b
docker-compose exec ollama ollama pull mistral:7b

# List installed models
docker-compose exec ollama ollama list
```

## 🎯 Usage Examples

### Basic Test Run

```bash
docker-compose run --rm app python main.py \
  --repo https://github.com/user/repo.git \
  --base-url http://host.docker.internal:8000 \
  --config /app/config.docker.yaml
```

### Test Specific Branch

```bash
docker-compose run --rm app python main.py \
  --repo https://github.com/user/repo.git \
  --base-url http://host.docker.internal:8000 \
  --branch develop \
  --config /app/config.docker.yaml
```

### Keep Repository After Test

```bash
docker-compose run --rm app python main.py \
  --repo https://github.com/user/repo.git \
  --base-url http://host.docker.internal:8000 \
  --keep-repo \
  --config /app/config.docker.yaml
```

### Access Reports

Reports are saved to `./reports` on your host machine:

```bash
# View reports
ls -lh reports/

# Open HTML report
open reports/test_report_*.html  # macOS
xdg-open reports/test_report_*.html  # Linux
start reports/test_report_*.html  # Windows
```

## 🔍 Monitoring & Debugging

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f app
docker-compose logs -f ollama

# Last 100 lines
docker-compose logs --tail=100 app
```

### Check Service Status

```bash
docker-compose ps
```

### Access Container Shell

```bash
# App container
docker-compose exec app bash

# Ollama container
docker-compose exec ollama sh
```

### Test Ollama Connection

```bash
# From host
curl http://localhost:11434/api/tags

# From app container
docker-compose exec app curl http://ollama:11434/api/tags
```

## 🚀 Production Deployment

### Environment Variables

Create `.env` file:

```env
# Ollama Configuration
OLLAMA_HOST=http://ollama:11434
OLLAMA_MODEL=deepseek-coder:6.7b

# Application Settings
LOG_LEVEL=INFO
REPORT_FORMAT=html,json
```

### Resource Limits

Edit `docker-compose.yml`:

```yaml
services:
  app:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
  
  ollama:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 16G  # Adjust based on model size
        reservations:
          cpus: '2'
          memory: 8G
```

### GPU Support (NVIDIA)

For GPU acceleration, update `docker-compose.yml`:

```yaml
services:
  ollama:
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

Requires [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html).

### Persistent Volumes

Models and data persist in Docker volumes:

```bash
# List volumes
docker volume ls

# Inspect volume
docker volume inspect mvp-v1-amt_ollama-data

# Backup models
docker run --rm -v mvp-v1-amt_ollama-data:/data -v $(pwd):/backup \
  alpine tar czf /backup/ollama-backup.tar.gz /data
```

## 🔄 Alternative: HuggingFace Deployment

If you prefer HuggingFace Transformers over Ollama:

```bash
# Use HuggingFace compose file
docker-compose -f docker-compose.huggingface.yml up -d

# Run application
docker-compose -f docker-compose.huggingface.yml run --rm app \
  python main.py --repo <URL> --base-url <URL>
```

**Note:** HuggingFace models are larger and require more disk space.

## 🛠️ Troubleshooting

### Ollama Not Starting

```bash
# Check logs
docker-compose logs ollama

# Restart service
docker-compose restart ollama

# Rebuild if needed
docker-compose up -d --force-recreate ollama
```

### Model Not Found

```bash
# List models in container
docker-compose exec ollama ollama list

# Pull model
docker-compose exec ollama ollama pull deepseek-coder:6.7b

# Verify model
docker-compose exec ollama ollama show deepseek-coder:6.7b
```

### Out of Memory

```bash
# Check container memory
docker stats

# Reduce model size or increase Docker memory limit
# Edit docker-compose.yml to use smaller model
```

### Network Issues

```bash
# Test connectivity between containers
docker-compose exec app ping ollama

# Check network
docker network inspect mvp-v1-amt_ai-testing-network
```

### Permission Issues

```bash
# Fix volume permissions (Linux)
sudo chown -R $USER:$USER repositories reports screenshots

# Or run with user mapping
docker-compose run --rm --user $(id -u):$(id -g) app ...
```

## 📊 Performance Optimization

### 1. Use GPU (if available)

```yaml
services:
  ollama:
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

### 2. Adjust Model Size

- **6-7B models**: Fast, good quality, 8GB+ RAM
- **13B models**: Better quality, 16GB+ RAM
- **15B+ models**: Best quality, 32GB+ RAM

### 3. Cache Models

Models are cached in Docker volumes and persist between runs.

### 4. Parallel Processing

Run multiple test containers (with resource limits):

```bash
docker-compose up -d --scale app=3
```

## 🔒 Security Considerations

1. **Network Isolation**: Services communicate via internal Docker network
2. **Volume Mounts**: Only mount necessary directories
3. **Read-only Config**: Config files mounted as read-only
4. **No Root**: Consider running containers as non-root user
5. **Secrets**: Use Docker secrets for sensitive data

## 📝 Common Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# Stop and remove volumes (⚠️ deletes models)
docker-compose down -v

# Rebuild application
docker-compose build app

# View resource usage
docker stats

# Clean up unused resources
docker system prune -a

# Export model
docker-compose exec ollama ollama export deepseek-coder:6.7b > model.tar

# Import model
docker-compose exec -T ollama ollama import < model.tar
```

## 🎉 Next Steps

1. ✅ Docker setup complete
2. ✅ Ollama service running
3. ✅ Model downloaded
4. 🚀 Run your first test!

```bash
docker-compose run --rm app python main.py \
  --repo https://github.com/user/repo.git \
  --base-url http://host.docker.internal:8000
```

---

**Need Help?** Check the main README.md or open an issue.

