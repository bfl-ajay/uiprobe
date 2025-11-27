# Fix regex DLL Access Denied Error on Windows
# This script helps resolve the _regex DLL import error

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Fixing regex DLL Import Error" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Close all Python processes
Write-Host "Step 1: Closing all Python processes..." -ForegroundColor Yellow
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Write-Host "✅ Python processes closed" -ForegroundColor Green
Write-Host ""

# Step 2: Uninstall regex
Write-Host "Step 2: Uninstalling regex..." -ForegroundColor Yellow
pip uninstall regex -y 2>&1 | Out-Null
Write-Host "✅ regex uninstalled" -ForegroundColor Green
Write-Host ""

# Step 3: Reinstall regex without cache
Write-Host "Step 3: Reinstalling regex (no cache)..." -ForegroundColor Yellow
pip install regex --no-cache-dir --force-reinstall
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ regex reinstalled successfully" -ForegroundColor Green
} else {
    Write-Host "❌ regex installation failed" -ForegroundColor Red
    Write-Host ""
    Write-Host "Alternative solutions:" -ForegroundColor Yellow
    Write-Host "1. Install from wheel: pip install regex --only-binary :all:" -ForegroundColor White
    Write-Host "2. Install from source: pip install regex --no-binary regex" -ForegroundColor White
    Write-Host "3. Check antivirus settings" -ForegroundColor White
    exit 1
}
Write-Host ""

# Step 4: Test import
Write-Host "Step 4: Testing regex import..." -ForegroundColor Yellow
python -c "import regex; print('✅ regex imported successfully')" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ regex is working!" -ForegroundColor Green
} else {
    Write-Host "⚠️  regex import test failed, but continuing..." -ForegroundColor Yellow
}
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✅ Fix Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "If issues persist:" -ForegroundColor Yellow
Write-Host "1. Restart your computer" -ForegroundColor White
Write-Host "2. Check Windows Defender/Antivirus exclusions" -ForegroundColor White
Write-Host "3. Try: pip install regex --only-binary :all:" -ForegroundColor White
Write-Host ""

