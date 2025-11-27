# 🪟 Windows Setup Guide for UIProbe

## Issue: Windows Long Path Support

If you encounter errors like:
```
ERROR: Could not install packages due to an OSError: [Errno 2] No such file or directory
HINT: This error might have occurred since this system does not have Windows Long Path support enabled
```

## Solution 1: Enable Windows Long Path Support (Recommended)

### Option A: Using PowerShell (Run as Administrator)

```powershell
# Check current status
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force

# Verify it was set
Get-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name "LongPathsEnabled"
```

**Important:** You need to restart your computer after enabling this.

### Option B: Using Registry Editor

1. Press `Win + R`, type `regedit`, press Enter
2. Navigate to: `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\FileSystem`
3. Find `LongPathsEnabled` (create if it doesn't exist)
4. Set value to `1` (DWORD)
5. Restart your computer

### Option C: Using Group Policy (Windows Pro/Enterprise)

1. Press `Win + R`, type `gpedit.msc`, press Enter
2. Navigate to: `Computer Configuration > Administrative Templates > System > Filesystem`
3. Enable "Enable Win32 long paths"
4. Restart your computer

## Solution 2: Use CPU-Only PyTorch (Faster Installation)

If you don't need GPU support, install CPU-only PyTorch which has shorter paths:

```powershell
# Uninstall existing torch if installed
pip uninstall torch torchvision torchaudio -y

# Install CPU-only version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Then install other requirements
pip install -r requirements.txt
```

## Solution 3: Use Virtual Environment in Shorter Path

Create a virtual environment in a shorter path:

```powershell
# Create venv in a shorter path (e.g., C:\venv\uiprobe)
cd C:\
python -m venv uiprobe-venv

# Activate it
.\uiprobe-venv\Scripts\Activate.ps1

# Navigate back to project
cd D:\RnD\HOZ-PYT-LINGUARD-360

# Install dependencies
pip install -r requirements.txt
```

## Solution 4: Install Dependencies Separately

Install heavy packages separately to avoid path issues:

```powershell
# Install core dependencies first
pip install playwright beautifulsoup4 lxml GitPython jinja2 weasyprint python-dotenv pyyaml colorama

# Install web server dependencies
pip install fastapi uvicorn websockets psutil

# Install AI dependencies (CPU-only to avoid long paths)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install transformers accelerate

# Install Playwright browsers
python -m playwright install chromium
```

## Quick Fix Script

Run this PowerShell script as Administrator:

```powershell
# Enable Long Path Support
$registryPath = "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem"
$propertyName = "LongPathsEnabled"
$propertyValue = 1

try {
    New-ItemProperty -Path $registryPath -Name $propertyName -Value $propertyValue -PropertyType DWORD -Force | Out-Null
    Write-Host "✅ Long Path support enabled successfully!" -ForegroundColor Green
    Write-Host "⚠️  Please restart your computer for changes to take effect." -ForegroundColor Yellow
} catch {
    Write-Host "❌ Error: You need to run PowerShell as Administrator" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
}
```

## After Enabling Long Path Support

1. **Restart your computer** (required!)
2. Then try installing again:

```powershell
pip install -r requirements.txt
python -m playwright install chromium
```

## Verify Installation

```powershell
# Check if packages are installed
python -c "import torch; import transformers; import fastapi; print('✅ All packages installed successfully!')"

# Check Playwright
python -m playwright --version
```

## Alternative: Use Docker (No Path Issues)

If you continue having issues, use Docker instead:

```powershell
# Build and run with Docker
docker-compose up -d
```

This avoids Windows path limitations entirely.

