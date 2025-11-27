# 🐳 Docker Quick Reference

Quick command reference for Docker deployment.

## 🚀 Setup

```bash
# Automated setup (recommended)
./scripts/docker-setup.sh          # Linux/macOS
.\scripts\docker-setup.ps1         # Windows

# Manual setup
docker-compose up -d ollama
docker-compose exec ollama ollama pull deepseek-coder:6.7b
```

## ▶️ Running Tests

```bash
# Basic test
docker-compose run --rm app python main.py \
  --repo <REPO_URL> --base-url <BASE_URL>

# With custom config
docker-compose run --rm app python main.py \
  --repo <REPO_URL> --base-url <BASE_URL> \
  --config /app/config.docker.yaml

# Specific branch
docker-compose run --rm app python main.py \
  --repo <REPO_URL> --base-url <BASE_URL> --branch develop
```

## 📊 Service Management

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f app
docker-compose logs -f ollama

# Check status
docker-compose ps
```

## 🤖 Model Management

```bash
# List models
docker-compose exec ollama ollama list

# Pull model
docker-compose exec ollama ollama pull deepseek-coder:6.7b

# Remove model
docker-compose exec ollama ollama rm deepseek-coder:6.7b

# Show model info
docker-compose exec ollama ollama show deepseek-coder:6.7b
```

## 🔍 Debugging

```bash
# Container shell
docker-compose exec app bash
docker-compose exec ollama sh

# Test Ollama connection
curl http://localhost:11434/api/tags

# Resource usage
docker stats

# Network inspection
docker network inspect mvp-v1-amt_ai-testing-network
```

## 📁 Accessing Data

```bash
# Reports (on host)
ls reports/
open reports/test_report_*.html

# View volumes
docker volume ls
docker volume inspect mvp-v1-amt_ollama-data
```

## 🔄 Maintenance

```bash
# Rebuild app
docker-compose build app

# Restart services
docker-compose restart

# Clean up
docker-compose down -v  # ⚠️ Removes volumes (models)
docker system prune -a  # Clean unused resources
```

## 🎯 Common Workflows

### First Time Setup
```bash
./scripts/docker-setup.sh
docker-compose run --rm app python main.py --repo <URL> --base-url <URL>
```

### Daily Usage
```bash
docker-compose run --rm app python main.py --repo <URL> --base-url <URL>
```

### Update Model
```bash
docker-compose exec ollama ollama pull codellama:13b
# Update config.docker.yaml: model: "codellama:13b"
```

### Backup Models
```bash
docker run --rm -v mvp-v1-amt_ollama-data:/data -v $(pwd):/backup \
  alpine tar czf /backup/ollama-backup.tar.gz /data
```

---

**Full Documentation**: See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)

