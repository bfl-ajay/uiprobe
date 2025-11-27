# 🚀 UIProbe - AI-Powered UI Testing Automation System

A fully automated, zero-human-intervention system for testing user interfaces with AI capabilities. This system scans Git repositories, tests all routes and pages, and generates industry-standard reports classified by bugs, errors, and suggestions.

## ✨ Features

- **🌐 Modern Web Interface**: Beautiful, real-time web dashboard for managing tests and monitoring system performance
- **📊 Real-Time Dashboard**: Live monitoring of CPU, memory, disk usage, and AI model status
- **📈 Live Progress Tracking**: Real-time WebSocket updates showing test progress step-by-step
- **🔍 Automated Code Scanning**: Automatically discovers routes, pages, and components from your codebase
- **🧪 UI Testing**: Tests all routes and HTML pages using Playwright
- **🤖 AI-Powered Analysis**: Uses AI to identify bugs, errors, and provide suggestions
- **📊 Industry-Standard Reports**: Generates comprehensive HTML, JSON, and PDF reports
- **🚀 Zero Human Intervention**: Fully automated process from start to finish
- **🔧 Multi-Framework Support**: Supports Django, Flask, FastAPI, React, Vue, Angular, and generic web projects
- **📸 Screenshot Capture**: Automatically captures screenshots of tested pages
- **♿ Accessibility Testing**: Checks for accessibility violations
- **⚡ Performance Metrics**: Measures and reports page load times and performance
- **☸️ Kubernetes Ready**: Production-ready deployment with persistent storage

## 📋 Requirements

- Python 3.8+
- Git
- Playwright browsers (installed automatically)
- **Local AI Model** (recommended) OR OpenAI/Anthropic API key

## 🚀 Quick Start

### Option A: Web Interface (Recommended - Easiest)

**Start the web server:**
```bash
python web_main.py
```

**Access the web interface:**
- Open your browser: `http://localhost:8000`
- Use the modern dashboard to start tests, monitor progress, and view results in real-time

See [WEB_INTERFACE.md](WEB_INTERFACE.md) for complete web interface documentation.

### Option B: Docker Deployment

```bash
# 1. Run automated setup
./scripts/docker-setup.sh  # Linux/macOS
# OR
.\scripts\docker-setup.ps1  # Windows

# 2. Run a test
docker-compose run --rm app python main.py \
  --repo https://github.com/user/repo.git \
  --base-url http://host.docker.internal:8000
```

See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) for complete Docker guide.

### Option C: Kubernetes Deployment

**Deploy to Kubernetes:**
```bash
# Apply the deployment YAML
kubectl apply -f uiprobe-dev.yaml

# Check deployment status
kubectl get pods -n portals-nginx -l app=uiprobe

# Access the service (after LoadBalancer IP is assigned)
kubectl get svc uiprobe-svc -n portals-nginx
```

**Web Interface URL:**
- After deployment, access via LoadBalancer IP or ingress: `http://<loadbalancer-ip>:8000`
- Or port-forward for local access: `kubectl port-forward svc/uiprobe-svc 8000:8000 -n portals-nginx`

See [DEPLOYMENT_TROUBLESHOOTING.md](DEPLOYMENT_TROUBLESHOOTING.md) for troubleshooting.

### Option B: Local Installation

### 1. Installation

```bash
# Clone or navigate to the project directory
cd MVP-V1-AMT

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### 2. Setup Local AI Model (Recommended)

**Option A: Using Ollama (Easiest)**

```bash
# Install Ollama from https://ollama.ai
# Then run the setup script:
python setup_local_model.py

# Or manually:
ollama pull deepseek-coder:6.7b
```

**Option B: Using HuggingFace Transformers**

```bash
pip install transformers torch accelerate
# Models will be downloaded automatically on first use
```

**Option C: Using Cloud API (Optional)**

Create a `.env` file for OpenAI/Anthropic (if not using local models):

```bash
OPENAI_API_KEY=your_openai_api_key_here
```

See [LOCAL_MODEL_SETUP.md](LOCAL_MODEL_SETUP.md) for detailed instructions.

### 3. Run the Automation

```bash
python main.py --repo https://github.com/user/repo.git --base-url http://localhost:8000
```

## 📖 Usage

### Basic Usage

```bash
python main.py --repo <GIT_REPO_URL> --base-url <BASE_URL>
```

### Advanced Usage

```bash
# Test a specific branch
python main.py --repo https://github.com/user/repo.git --base-url http://localhost:8000 --branch develop

# Use custom configuration
python main.py --repo https://github.com/user/repo.git --base-url http://localhost:8000 --config custom_config.yaml

# Keep cloned repository after testing
python main.py --repo https://github.com/user/repo.git --base-url http://localhost:8000 --keep-repo
```

### Command Line Arguments

- `--repo` (required): Git repository URL
- `--base-url` (required): Base URL of the application to test
- `--branch` (optional): Git branch to checkout
- `--config` (optional): Path to configuration file (default: `config.yaml`)
- `--keep-repo` (optional): Keep cloned repository after testing

## 📁 Project Structure

```
HOZ-PYT-LINGUAGUARD-360/
├── src/
│   ├── __init__.py
│   ├── git_handler.py          # Git repository operations
│   ├── code_scanner.py          # Code scanning and route discovery
│   ├── ui_tester.py             # UI testing automation
│   ├── ai_analyzer.py            # AI-powered analysis
│   ├── report_generator.py      # Report generation
│   ├── orchestrator.py           # Main orchestrator
│   ├── web_server.py            # FastAPI web server with WebSocket
│   └── utils/
│       ├── config_loader.py      # Configuration management
│       └── logger.py             # Logging utilities
├── web/
│   ├── index.html               # Web interface HTML
│   └── static/
│       ├── style.css            # Modern UI styles
│       └── app.js               # Frontend JavaScript
├── main.py                       # CLI entry point
├── web_main.py                   # Web server entry point
├── config.yaml                   # Configuration file
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Docker container definition
├── uiprobe-dev.yaml              # Kubernetes deployment manifest
├── .env                          # Environment variables (create this)
└── README.md                     # This file
```

## ⚙️ Configuration

Edit `config.yaml` to customize the system behavior:

```yaml
# AI Provider Settings
ai:
  provider: "ollama"  # Options: ollama, huggingface, openai
  model: "deepseek-coder:6.7b"  # Local model name
  base_url: "http://localhost:11434"  # Ollama endpoint
  temperature: 0.3

# Testing Settings
testing:
  browser: "chromium"  # chromium, firefox, or webkit
  headless: true
  timeout: 30000
  screenshot: true

# Report Settings
reports:
  output_directory: "./reports"
  format: ["html", "json"]  # html, json, pdf
```

## 📊 Report Structure

Reports are generated in the `./reports` directory and include:

### Classification Categories

1. **Bugs** 🐛
   - Functional errors
   - UI rendering issues
   - Accessibility violations
   - Performance issues

2. **Errors** ❌
   - JavaScript errors
   - Console errors
   - Network errors
   - Runtime errors

3. **Suggestions** 💡
   - Code improvements
   - UI/UX enhancements
   - Security recommendations
   - Performance optimizations
   - Accessibility improvements

### Report Formats

- **HTML**: Interactive, visually appealing report with charts and detailed findings
- **JSON**: Machine-readable format for integration with other tools
- **PDF**: Printable report format (requires WeasyPrint)

## 🔧 Supported Frameworks

The system automatically detects and supports:

- **Backend**: Django, Flask, FastAPI
- **Frontend**: React, Vue, Angular
- **Generic**: Any web project with HTML files

## 🎯 How It Works

1. **Repository Cloning**: Clones the Git repository to a local directory
2. **Code Scanning**: Scans the codebase to discover routes, pages, and components
3. **UI Testing**: Tests each discovered route/page using Playwright
4. **AI Analysis**: Analyzes test results using AI to identify issues and provide suggestions
5. **Report Generation**: Generates comprehensive reports in multiple formats

## 📝 Example Output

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

================================================================================
Automation completed successfully!
================================================================================
Reports generated:
  - HTML: ./reports/test_report_20240101_120000.html
  - JSON: ./reports/test_report_20240101_120000.json

✅ Automation completed successfully!
📊 Health Score: 75/100
🐛 Bugs: 3
❌ Errors: 5
💡 Suggestions: 12
```

## 🌐 Web Interface

UIProbe includes a modern web interface with:

- **Real-Time Dashboard**: Monitor system resources (CPU, memory, disk) with live charts
- **Interactive Testing**: Start tests directly from the web UI
- **Live Progress**: Real-time WebSocket updates showing test progress
- **Session Management**: View and manage all test sessions
- **Results Visualization**: Beautiful charts and statistics

**Access the Web Interface:**
- Local: `http://localhost:8000`
- Kubernetes: `http://<loadbalancer-ip>:8000` or via ingress
- Docker: `http://localhost:8000` (if port is mapped)

See [WEB_INTERFACE.md](WEB_INTERFACE.md) for complete documentation.

## 🐳 Docker Deployment

The system is fully containerized and ready for Docker deployment:

- **Complete Docker setup** with Ollama service
- **Automated setup scripts** for quick deployment
- **Production-ready** configuration
- **GPU support** for faster inference
- **Persistent volumes** for models and data
- **Web interface** included in container

**Quick Docker Start:**
```bash
./scripts/docker-setup.sh  # Automated setup
docker-compose run --rm app python main.py --repo <URL> --base-url <URL>
```

See [DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md) for complete documentation.

## ☸️ Kubernetes Deployment

UIProbe is production-ready for Kubernetes deployment:

**Deployment Details:**
- **Namespace**: `portals-nginx`
- **Image**: `bflsuperappacr.azurecr.io/hoz-pyt-linguaguard-360:<tag>`
- **Service**: LoadBalancer on port 8000
- **Persistent Storage**: 
  - Model cache: 10Gi
  - Reports: 5Gi
  - Repositories: 5Gi

**Deploy:**
```bash
# Replace image tag in YAML or let CI/CD handle it
kubectl apply -f uiprobe-dev.yaml

# Check status
kubectl get pods -n portals-nginx -l app=uiprobe
kubectl get svc uiprobe-svc -n portals-nginx
```

**Access URLs:**
- Service URL: `http://<loadbalancer-ip>:8000`
- Port Forward: `kubectl port-forward svc/uiprobe-svc 8000:8000 -n portals-nginx`
- Then access: `http://localhost:8000`

See [DEPLOYMENT_TROUBLESHOOTING.md](DEPLOYMENT_TROUBLESHOOTING.md) for troubleshooting.

## 🛠️ Troubleshooting

### Playwright Browser Installation

If you encounter browser-related errors:

```bash
playwright install chromium
playwright install --help  # For more options
```

### API Key Issues

Make sure your API key is set in the `.env` file:

```bash
# Check if the key is loaded
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('Key found' if os.getenv('OPENAI_API_KEY') else 'Key not found')"
```

### Permission Issues

If you encounter permission errors when cloning repositories:

- Ensure Git is properly configured
- Check repository access permissions
- Use SSH keys for private repositories

## 🔒 Security Notes

- Never commit your `.env` file to version control
- API keys are sensitive information - keep them secure
- The system clones repositories locally - ensure you have disk space

## 📄 License

This project is provided as-is for automation and testing purposes.

## 🤝 Contributing

This is an automation system. To extend functionality:

1. Modify the relevant module in `src/`
2. Update `config.yaml` for new configuration options
3. Test with your own repositories

## 🔗 Access URLs

### Local Development
- **Web Interface**: `http://localhost:8000`
- **API**: `http://localhost:8000/api/`
- **WebSocket**: `ws://localhost:8000/ws`

### Kubernetes Deployment
- **Service**: `http://<loadbalancer-ip>:8000`
- **Port Forward**: `kubectl port-forward svc/uiprobe-svc 8000:8000 -n portals-nginx`
- **Namespace**: `portals-nginx`

### Docker Deployment
- **Web Interface**: `http://localhost:8000` (if port mapped)
- **Internal**: `http://<container-ip>:8000`

## 📞 Support

For issues or questions:
1. Check the logs in the console output
2. Review the generated reports for detailed error information
3. Ensure all dependencies are installed correctly
4. Check [DEPLOYMENT_TROUBLESHOOTING.md](DEPLOYMENT_TROUBLESHOOTING.md) for deployment issues
5. Review [WEB_INTERFACE.md](WEB_INTERFACE.md) for web interface usage

## 🎉 Features in Detail

### Automated Route Discovery
- Detects routes from URL patterns, decorators, and configuration files
- Supports multiple frameworks automatically
- Handles nested routes and dynamic parameters

### Comprehensive Testing
- Tests page load times
- Captures console errors
- Monitors network requests
- Checks accessibility compliance
- Validates UI elements

### AI-Powered Analysis
- Context-aware bug detection
- Intelligent error classification
- Actionable suggestions with recommendations
- Severity-based prioritization

### Professional Reports
- Visual HTML reports with charts
- Machine-readable JSON format
- Printable PDF reports
- Screenshot integration
- Detailed findings with recommendations

---

**Built with ❤️ for automated UI testing**

