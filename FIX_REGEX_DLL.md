# Fixing regex DLL Import Error on Windows

## Problem
```
DLL load failed while importing _regex: Access is denied.
```

This error occurs when Windows blocks access to the `regex` package's DLL file, often due to:
- Antivirus/Windows Defender blocking the DLL
- File permissions issues
- DLL locked by another process
- Corrupted installation

## Quick Fix (Try This First)

### Option 1: Reinstall regex (Recommended)
```powershell
# Close all Python processes first
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force

# Uninstall and reinstall
pip uninstall regex -y
pip install regex --no-cache-dir --force-reinstall

# Test
python -c "import regex; print('Success!')"
```

### Option 2: Install from pre-built wheel
```powershell
pip uninstall regex -y
pip install regex --only-binary :all:
```

### Option 3: Install from source
```powershell
pip uninstall regex -y
pip install regex --no-binary regex
```

## Automated Fix Script

Run the provided script:
```powershell
.\fix-regex-dll.ps1
```

## If Still Failing

### Check Antivirus
1. Temporarily disable Windows Defender/Antivirus
2. Add Python installation directory to exclusions
3. Add `%LOCALAPPDATA%\Programs\Python` to exclusions

### Check File Permissions
1. Right-click Python installation folder
2. Properties → Security → Edit
3. Give "Full Control" to your user account

### Alternative: Use Virtual Environment
```powershell
# Create fresh virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Last Resort: Reinstall Python
If nothing works, reinstall Python with:
- ✅ "Add Python to PATH" checked
- ✅ "Install for all users" (if you have admin rights)

## Testing

After fixing, test with:
```powershell
python -c "import regex; print('✅ regex works')"
python -c "from transformers import AutoTokenizer; print('✅ transformers works')"
python web_main.py
```

## Notes

- The `regex` package is a dependency of `transformers`
- This is a Windows-specific issue
- The error handling in `src/ai_analyzer.py` now provides better error messages

