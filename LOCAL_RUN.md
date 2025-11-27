# 🚀 Running UIProbe Locally

Quick guide to run UIProbe on your local machine.

## Prerequisites

- Python 3.8 or higher
- Git installed
- At least 8GB RAM (16GB+ recommended for AI models)
- 20GB+ free disk space

## Step 1: Install Dependencies

```bash
# Navigate to project directory
cd HOZ-PYT-LINGUAGUARD-360

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browsers
python -m playwright install chromium
python -m playwright install-deps chromium
```

## Step 2: Verify Configuration

Check that `config.yaml` exists and is configured:

```bash
# View config (optional)
cat config.yaml
```

The default configuration uses HuggingFace (inbuilt AI solution), so no external services are needed.

## Step 3: Run the Web Interface

### Option A: Using web_main.py (Recommended)

```bash
python web_main.py
```

### Option B: Using uvicorn directly

```bash
uvicorn src.web_server:app --host 0.0.0.0 --port 8000 --reload
```

The `--reload` flag enables auto-reload on code changes (useful for development).

## Step 4: Access the Web Interface

Open your browser and navigate to:

```
http://localhost:8000
```

You should see the UIProbe dashboard with:
- Real-time system metrics (CPU, Memory, Disk)
- AI Model Status
- Test configuration form
- Recent test sessions

## Step 5: Run a Test

1. Fill in the test form:
   - **Repository URL**: e.g., `https://github.com/user/repo.git`
   - **Base URL**: e.g., `http://localhost:3000` (the app you want to test)
   - **Branch** (optional): e.g., `main`, `develop`

2. Click **"Start Test"**

3. Watch real-time progress in the dashboard

## Alternative: Run CLI Mode

If you prefer command-line interface:

```bash
python main.py --repo https://github.com/user/repo.git --base-url http://localhost:8000
```

## Troubleshooting

### Port Already in Use

If port 8000 is already in use:

```bash
# Use a different port
uvicorn src.web_server:app --host 0.0.0.0 --port 8001
```

Then access: `http://localhost:8001`

### Playwright Browser Issues

```bash
# Reinstall Playwright browsers
python -m playwright install chromium --force
```

### Missing Dependencies

```bash
# Reinstall all dependencies
pip install -r requirements.txt --upgrade
```

### AI Model Loading Issues

The first run will download the HuggingFace model (can take several minutes and ~10GB+ space). Ensure you have:
- Sufficient disk space
- Stable internet connection
- Patience for first-time model download

## Development Mode

For development with auto-reload:

```bash
uvicorn src.web_server:app --host 0.0.0.0 --port 8000 --reload
```

This will automatically restart the server when you make code changes.

## Stopping the Server

Press `Ctrl+C` in the terminal to stop the server.


