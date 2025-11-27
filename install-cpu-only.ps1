# Quick Install Script - CPU-Only PyTorch (No Long Path Issues)
# This avoids the Windows Long Path problem by using CPU-only PyTorch

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Installing UIProbe Dependencies" -ForegroundColor Cyan
Write-Host "  Using CPU-Only PyTorch (No GPU)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Uninstall existing PyTorch if present
Write-Host "Step 1: Cleaning up existing PyTorch..." -ForegroundColor Yellow
pip uninstall torch torchvision torchaudio -y 2>$null
Write-Host "✅ Cleanup complete" -ForegroundColor Green
Write-Host ""

# Step 2: Install CPU-only PyTorch
Write-Host "Step 2: Installing CPU-only PyTorch..." -ForegroundColor Yellow
Write-Host "This avoids Windows Long Path issues..." -ForegroundColor Gray
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ PyTorch installed successfully" -ForegroundColor Green
} else {
    Write-Host "❌ PyTorch installation failed" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 3: Install other dependencies
Write-Host "Step 3: Installing other dependencies..." -ForegroundColor Yellow
pip install playwright beautifulsoup4 lxml GitPython jinja2 weasyprint python-dotenv pyyaml colorama fastapi "uvicorn[standard]" websockets psutil transformers accelerate
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "❌ Some dependencies failed to install" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 4: Install Playwright browsers
Write-Host "Step 4: Installing Playwright browsers..." -ForegroundColor Yellow
python -m playwright install chromium
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Playwright installed successfully" -ForegroundColor Green
} else {
    Write-Host "⚠️  Playwright installation had issues, but continuing..." -ForegroundColor Yellow
}
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✅ Installation Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Run the web server: python web_main.py" -ForegroundColor White
Write-Host "2. Open browser: http://localhost:8000" -ForegroundColor White
Write-Host ""

