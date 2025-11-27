# 🌐 UIProbe Web Interface

Modern, real-time web interface for UIProbe - AI-Powered UI Testing Automation.

## ✨ Features

- **📊 Real-time Dashboard**: Monitor CPU, Memory, Disk usage, and AI model status
- **🧪 Interactive Testing**: Start tests directly from the web interface
- **📈 Live Progress Tracking**: See real-time progress with WebSocket updates
- **📋 Session Management**: View and manage all test sessions
- **🎨 Modern UI**: Beautiful, responsive design with smooth animations

## 🚀 Getting Started

### Start the Web Server

```bash
# Using Python directly
python web_main.py

# Or using uvicorn
uvicorn src.web_server:app --host 0.0.0.0 --port 8000
```

### Access the Interface

Open your browser and navigate to:
```
http://localhost:8000
```

## 📖 Usage Guide

### Starting a Test

1. **Fill in the Test Form**:
   - **Repository URL**: Git repository to clone and scan (e.g., `https://github.com/user/repo.git`)
   - **Base URL**: The application URL to test (e.g., `http://localhost:8000`)
   - **Branch** (Optional): Specific branch to checkout

2. **Click "Start Test"**: The test will begin and you'll see real-time progress

### Monitoring Progress

The progress section shows:
- **Current Step**: Which phase of testing is running
- **Progress Bar**: Overall completion percentage
- **Step Indicators**: Visual progress through all 5 steps:
  1. Clone Repository
  2. Scan Codebase
  3. Test UI
  4. AI Analysis
  5. Generate Reports

### Viewing Results

After completion, you'll see:
- **Health Score**: Overall application health (0-100)
- **Bugs Count**: Number of bugs found
- **Errors Count**: Number of errors detected
- **Suggestions Count**: Improvement suggestions

### Dashboard Metrics

The dashboard displays real-time system metrics:
- **CPU Usage**: Current CPU utilization with live chart
- **Memory Usage**: RAM usage with trend visualization
- **Disk Usage**: Storage utilization
- **AI Model Status**: Connection status and available models

## 🔌 API Endpoints

### Start Test
```http
POST /api/test/start
Content-Type: application/json

{
  "repo_url": "https://github.com/user/repo.git",
  "base_url": "http://localhost:8000",
  "branch": "main"
}
```

### Get Test Status
```http
GET /api/test/{session_id}
```

### Get Test Results
```http
GET /api/test/{session_id}/results
```

### List All Sessions
```http
GET /api/sessions
```

### System Stats
```http
GET /api/system/stats
```

### System Metrics
```http
GET /api/system/metrics
```

## 🔌 WebSocket Connection

The interface uses WebSocket for real-time updates:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  // Handle: progress, complete, error
};
```

### Message Types

- **progress**: Test progress update
- **complete**: Test completed successfully
- **error**: Test failed with error details

## 🐳 Docker Deployment

The web interface is automatically available when running the Docker container:

```bash
docker build -t uiprobe .
docker run -p 8000:8000 uiprobe
```

Then access: `http://localhost:8000`

## 🎨 UI Features

### Modern Design
- Dark theme with gradient accents
- Smooth animations and transitions
- Responsive layout for all screen sizes
- Real-time chart visualizations

### User Experience
- Instant feedback on actions
- Clear progress indicators
- Intuitive navigation
- Error handling with helpful messages

## 🔧 Configuration

The web server uses the same configuration as the CLI tool (`config.yaml`). Make sure your AI provider (Ollama, OpenAI, etc.) is properly configured.

## 📝 Notes

- The web interface requires the same dependencies as the CLI tool
- Ollama should be running for AI analysis (if using local models)
- Test sessions are stored in memory (will be lost on server restart)
- For production, consider adding authentication and persistent storage

## 🐛 Troubleshooting

### WebSocket Connection Issues
- Check firewall settings
- Ensure port 8000 is accessible
- Verify CORS settings if accessing from different domain

### Tests Not Starting
- Verify repository URL is accessible
- Check base URL is reachable
- Ensure Ollama is running (if using local models)

### Metrics Not Updating
- Check browser console for errors
- Verify WebSocket connection is established
- Ensure `/api/system/metrics` endpoint is accessible

