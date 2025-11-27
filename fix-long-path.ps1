# Fix Windows Long Path Support for UIProbe
# Run this script as Administrator

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Windows Long Path Support Fix" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "❌ This script must be run as Administrator!" -ForegroundColor Red
    Write-Host ""
    Write-Host "To run as Administrator:" -ForegroundColor Yellow
    Write-Host "1. Right-click PowerShell" -ForegroundColor Yellow
    Write-Host "2. Select 'Run as Administrator'" -ForegroundColor Yellow
    Write-Host "3. Navigate to project directory" -ForegroundColor Yellow
    Write-Host "4. Run: .\fix-long-path.ps1" -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Running as Administrator" -ForegroundColor Green
Write-Host ""

# Check current status
$registryPath = "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem"
$propertyName = "LongPathsEnabled"

try {
    $currentValue = Get-ItemProperty -Path $registryPath -Name $propertyName -ErrorAction SilentlyContinue
    
    if ($currentValue -and $currentValue.LongPathsEnabled -eq 1) {
        Write-Host "✅ Long Path support is already enabled!" -ForegroundColor Green
        Write-Host ""
        Write-Host "If you're still having issues:" -ForegroundColor Yellow
        Write-Host "1. Restart your computer (if you haven't already)" -ForegroundColor Yellow
        Write-Host "2. Try installing with CPU-only PyTorch:" -ForegroundColor Yellow
        Write-Host "   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu" -ForegroundColor Cyan
    } else {
        Write-Host "Enabling Long Path support..." -ForegroundColor Yellow
        
        # Enable Long Path Support
        New-ItemProperty -Path $registryPath -Name $propertyName -Value 1 -PropertyType DWORD -Force | Out-Null
        
        Write-Host "✅ Long Path support enabled successfully!" -ForegroundColor Green
        Write-Host ""
        Write-Host "⚠️  IMPORTANT: You must restart your computer for this to take effect!" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "After restarting, run:" -ForegroundColor Cyan
        Write-Host "  pip install -r requirements.txt" -ForegroundColor White
    }
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "Alternative: Install CPU-only PyTorch (no restart needed):" -ForegroundColor Yellow
    Write-Host "  pip uninstall torch torchvision torchaudio -y" -ForegroundColor Cyan
    Write-Host "  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu" -ForegroundColor Cyan
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan

