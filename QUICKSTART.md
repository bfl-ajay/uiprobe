# 🚀 Quick Start Guide

Get up and running with the AI UI Testing Automation System in 5 minutes!

## 🐳 Docker (Recommended - Easiest)

**Fastest way to get started:**

```bash
# 1. Run automated setup
./scripts/docker-setup.sh  # Linux/macOS
.\scripts\docker-setup.ps1  # Windows

# 2. Run your first test
docker-compose run --rm app python main.py \
  --repo https://github.com/user/repo.git \
  --base-url http://host.docker.internal:8000
```

That's it! Everything is containerized and ready to go.

See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) for complete Docker guide.

---

## 💻 Local Installation

## Step 1: Setup Environment

```bash
# Run the setup script
python setup.py
```

This will:
- ✅ Check Python version (3.8+)
- ✅ Check Git installation
- ✅ Install all dependencies
- ✅ Install Playwright browsers
- ✅ Create .env file

## Step 2: Configure API Key

Edit the `.env` file and add your API key:

```bash
# For OpenAI
OPENAI_API_KEY=sk-your-actual-key-here

# OR for Anthropic
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

Get your API key:
- OpenAI: https://platform.openai.com/api-keys
- Anthropic: https://console.anthropic.com/

## Step 3: Run Your First Test

```bash
python main.py --repo https://github.com/user/repo.git --base-url http://localhost:8000
```

Replace:
- `https://github.com/user/repo.git` with your repository URL
- `http://localhost:8000` with your application's base URL

## Step 4: View Reports

Reports are generated in the `./reports` directory:

```bash
# Open HTML report
start reports/test_report_*.html  # Windows
open reports/test_report_*.html    # macOS
xdg-open reports/test_report_*.html  # Linux
```

## Common Use Cases

### Test a Specific Branch

```bash
python main.py --repo https://github.com/user/repo.git --base-url http://localhost:8000 --branch develop
```

### Test a Production URL

```bash
python main.py --repo https://github.com/user/repo.git --base-url https://example.com
```

### Keep Repository After Testing

```bash
python main.py --repo https://github.com/user/repo.git --base-url http://localhost:8000 --keep-repo
```

## Troubleshooting

### "API key not found"
- Make sure `.env` file exists in the project root
- Check that the API key is set correctly (no quotes, no spaces)

### "Playwright browser not found"
```bash
playwright install chromium
```

### "Git clone failed"
- Check repository URL is correct
- Verify you have access to the repository
- For private repos, use SSH URLs or ensure credentials are configured

### "Module not found"
```bash
pip install -r requirements.txt
```

## What Happens During Testing?

1. **Clone** - Repository is cloned locally
2. **Scan** - Code is scanned for routes and pages
3. **Test** - Each route/page is tested automatically
4. **Analyze** - AI analyzes results for bugs, errors, and suggestions
5. **Report** - Comprehensive reports are generated

## Expected Output

```
================================================================================
Starting AI UI Testing Automation System
================================================================================

[Step 1/5] Cloning repository...
Repository cloned successfully: main

[Step 2/5] Scanning codebase...
Found 15 routes and 8 pages

[Step 3/5] Testing user interfaces...
Completed testing 15 routes

[Step 4/5] Analyzing results with AI...
Analysis complete: 3 bugs, 5 errors, 12 suggestions

[Step 5/5] Generating reports...

✅ Automation completed successfully!
📊 Health Score: 75/100
🐛 Bugs: 3
❌ Errors: 5
💡 Suggestions: 12
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Customize `config.yaml` for your specific needs
- Integrate reports into your CI/CD pipeline

---

**Happy Testing! 🎉**

