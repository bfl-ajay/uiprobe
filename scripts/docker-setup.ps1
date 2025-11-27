# Docker setup script for Windows PowerShell
# AI UI Testing Automation System

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "🐳 Docker Setup for AI UI Testing System" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

# Check if Docker is installed
try {
    $dockerVersion = docker --version
    Write-Host "✅ Docker is installed: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker is not installed" -ForegroundColor Red
    Write-Host "Please install Docker Desktop from: https://docs.docker.com/desktop/install/windows-install/" -ForegroundColor Yellow
    exit 1
}

# Check if Docker Compose is installed
try {
    $composeVersion = docker compose version
    Write-Host "✅ Docker Compose is installed: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker Compose is not installed" -ForegroundColor Red
    exit 1
}

# Create necessary directories
Write-Host ""
Write-Host "📁 Creating directories..." -ForegroundColor Cyan
$dirs = @("repositories", "reports", "screenshots", "videos")
foreach ($dir in $dirs) {
    if (!(Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir | Out-Null
        Write-Host "   Created: $dir" -ForegroundColor Gray
    }
}
Write-Host "✅ Directories created" -ForegroundColor Green

# Copy Docker config if it doesn't exist
if (!(Test-Path "config.docker.yaml")) {
    Write-Host "⚠️  config.docker.yaml not found, using default config.yaml" -ForegroundColor Yellow
}

# Build and start services
Write-Host ""
Write-Host "🔨 Building Docker images..." -ForegroundColor Cyan
docker-compose build

Write-Host ""
Write-Host "🚀 Starting Ollama service..." -ForegroundColor Cyan
docker-compose up -d ollama

# Wait for Ollama to be ready
Write-Host ""
Write-Host "⏳ Waiting for Ollama to be ready..." -ForegroundColor Cyan
$timeout = 60
$elapsed = 0
$ready = $false

while ($elapsed -lt $timeout -and !$ready) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -TimeoutSec 2 -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ Ollama is ready!" -ForegroundColor Green
            $ready = $true
            break
        }
    } catch {
        # Service not ready yet
    }
    Write-Host "   Waiting... ($elapsed/$timeout seconds)" -ForegroundColor Gray
    Start-Sleep -Seconds 2
    $elapsed += 2
}

if (!$ready) {
    Write-Host "⚠️  Ollama took longer than expected to start" -ForegroundColor Yellow
    Write-Host "   You can check status with: docker-compose logs ollama" -ForegroundColor Gray
}

# Pull recommended model
Write-Host ""
Write-Host "📥 Pulling recommended AI model (this may take a while)..." -ForegroundColor Cyan
Write-Host "   Model: deepseek-coder:6.7b" -ForegroundColor Gray
docker-compose exec -T ollama ollama pull deepseek-coder:6.7b
if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠️  Could not pull model automatically" -ForegroundColor Yellow
    Write-Host "   You can pull it manually with:" -ForegroundColor Gray
    Write-Host "   docker-compose exec ollama ollama pull deepseek-coder:6.7b" -ForegroundColor Gray
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✅ Docker setup completed!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📝 Next steps:" -ForegroundColor Cyan
Write-Host "   1. Verify Ollama is running:" -ForegroundColor White
Write-Host "      docker-compose ps" -ForegroundColor Gray
Write-Host ""
Write-Host "   2. List available models:" -ForegroundColor White
Write-Host "      docker-compose exec ollama ollama list" -ForegroundColor Gray
Write-Host ""
Write-Host "   3. Run a test:" -ForegroundColor White
Write-Host "      docker-compose run --rm app python main.py --repo <REPO_URL> --base-url <BASE_URL>" -ForegroundColor Gray
Write-Host ""
Write-Host "   4. View logs:" -ForegroundColor White
Write-Host "      docker-compose logs -f app" -ForegroundColor Gray
Write-Host ""

