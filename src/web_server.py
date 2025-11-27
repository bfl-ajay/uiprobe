"""FastAPI web server for UIProbe web interface."""
import asyncio
import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Callable
from uuid import uuid4

# Try to import psutil, make it optional if it fails
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    import logging
    logging.warning("psutil not available, system metrics will be limited")

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Body
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.orchestrator import AutomationOrchestrator
from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logger

logger = setup_logger()

app = FastAPI(title="UIProbe - AI-Powered UI Testing", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store active connections and test sessions
active_connections: List[WebSocket] = []
test_sessions: Dict[str, dict] = {}
progress_callbacks: Dict[str, Callable] = {}

# Mount static files - support both root and /uiprobe paths
static_dir = Path(__file__).parent.parent / "web" / "static"
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uiprobe/static", StaticFiles(directory=str(static_dir)), name="static")
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static-root")

# Create a router for /uiprobe prefix
from fastapi import APIRouter
uiprobe_router = APIRouter()


class TestRequest(BaseModel):
    repo_url: str
    base_url: str
    branch: Optional[str] = None


class ProgressEmitter:
    """Emit progress updates to connected clients."""
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.start_time = time.time()
    
    async def emit(self, event_type: str, data: dict):
        """Emit progress event to all connected clients."""
        message = {
            "type": event_type,
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }
        
        # Update session state
        if self.session_id in test_sessions:
            test_sessions[self.session_id]["last_update"] = datetime.now().isoformat()
            test_sessions[self.session_id]["events"].append(message)
        
        # Broadcast to all connected clients
        disconnected = []
        for connection in active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending message: {e}")
                disconnected.append(connection)
        
        # Remove disconnected connections
        for conn in disconnected:
            if conn in active_connections:
                active_connections.remove(conn)


@app.get("/", response_class=HTMLResponse)
async def get_index():
    """Serve the main web interface."""
    return await get_uiprobe_index()

@app.get("/uiprobe", response_class=HTMLResponse)
async def get_uiprobe_index():
    """Serve the main web interface at /uiprobe path."""
    html_file = Path(__file__).parent.parent / "web" / "index.html"
    if html_file.exists():
        content = html_file.read_text(encoding='utf-8')
        # Inject base path into HTML
        content = content.replace('href="/static/', 'href="/uiprobe/static/')
        content = content.replace('src="/static/', 'src="/uiprobe/static/')
        return HTMLResponse(content=content)
    return HTMLResponse("<h1>UIProbe Web Interface</h1><p>Please ensure web/index.html exists</p>")


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates."""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                if message.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        active_connections.remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in active_connections:
            active_connections.remove(websocket)

@app.websocket("/uiprobe/ws")
async def websocket_endpoint_uiprobe(websocket: WebSocket):
    """WebSocket endpoint for real-time updates at /uiprobe path."""
    await websocket_handle(websocket)

async def websocket_handle(websocket: WebSocket):
    """Handle WebSocket connection."""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                if message.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        active_connections.remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in active_connections:
            active_connections.remove(websocket)


@app.post("/api/test/start")
async def start_test(request: TestRequest):
    """Start a new UI test."""
    session_id = str(uuid4())
    
    # Create progress emitter
    emitter = ProgressEmitter(session_id)
    
    # Initialize test session
    test_sessions[session_id] = {
        "id": session_id,
        "status": "starting",
        "repo_url": request.repo_url,
        "base_url": request.base_url,
        "branch": request.branch,
        "started_at": datetime.now().isoformat(),
        "events": [],
        "results": None
    }
    
    # Run test in background
    asyncio.create_task(run_test_async(session_id, request.repo_url, request.base_url, request.branch, emitter))
    
    return {
        "success": True,
        "session_id": session_id,
        "message": "Test started successfully"
    }

@app.post("/uiprobe/api/test/start")
async def start_test_uiprobe(request: TestRequest):
    """Start a new UI test."""
    session_id = str(uuid4())
    
    # Create progress emitter
    emitter = ProgressEmitter(session_id)
    
    # Initialize test session
    test_sessions[session_id] = {
        "id": session_id,
        "status": "starting",
        "repo_url": request.repo_url,
        "base_url": request.base_url,
        "branch": request.branch,
        "started_at": datetime.now().isoformat(),
        "events": [],
        "results": None
    }
    
    # Run test in background
    asyncio.create_task(run_test_async(session_id, request.repo_url, request.base_url, request.branch, emitter))
    
    return {
        "success": True,
        "session_id": session_id,
        "message": "Test started successfully"
    }


async def run_test_async(session_id: str, repo_url: str, base_url: str, 
                         branch: Optional[str], emitter: ProgressEmitter):
    """Run test asynchronously with progress updates."""
    try:
        # Update status to running
        if session_id in test_sessions:
            test_sessions[session_id]["status"] = "running"
        
        config = ConfigLoader()
        orchestrator = AutomationOrchestrator()
        
        # Step 1: Clone repository
        await emitter.emit("progress", {
            "step": 1,
            "total_steps": 5,
            "step_name": "Cloning Repository",
            "message": f"Cloning {repo_url}...",
            "progress": 0
        })
        
        repo_path = orchestrator.git_handler.clone_repository(repo_url, branch)
        repo_info = orchestrator.git_handler.get_repository_info(repo_path)
        
        await emitter.emit("progress", {
            "step": 1,
            "total_steps": 5,
            "step_name": "Cloning Repository",
            "message": f"Repository cloned: {repo_info.get('branch', 'N/A')}",
            "progress": 100
        })
        
        # Step 2: Scan code
        await emitter.emit("progress", {
            "step": 2,
            "total_steps": 5,
            "step_name": "Scanning Codebase",
            "message": "Discovering routes and pages...",
            "progress": 0
        })
        
        code_scan_results = orchestrator.code_scanner.scan_repository(repo_path)
        
        await emitter.emit("progress", {
            "step": 2,
            "total_steps": 5,
            "step_name": "Scanning Codebase",
            "message": f"Found {code_scan_results['total_routes']} routes and {code_scan_results['total_pages']} pages",
            "progress": 100,
            "data": {
                "routes_count": code_scan_results['total_routes'],
                "pages_count": code_scan_results['total_pages']
            }
        })
        
        # Step 3: Test UI
        await emitter.emit("progress", {
            "step": 3,
            "total_steps": 5,
            "step_name": "Testing UI",
            "message": "Initializing browser...",
            "progress": 0
        })
        
        await orchestrator.ui_tester.initialize()
        
        routes_to_test = code_scan_results.get("routes", [])
        if not routes_to_test:
            routes_to_test = [{"path": "/", "type": "base"}]
        
        total_routes = len(routes_to_test)
        test_results = []
        
        for idx, route in enumerate(routes_to_test):
            await emitter.emit("progress", {
                "step": 3,
                "total_steps": 5,
                "step_name": "Testing UI",
                "message": f"Testing route {idx + 1}/{total_routes}: {route.get('path', '/')}",
                "progress": int((idx / total_routes) * 100),
                "data": {
                    "current_route": route.get("path", "/"),
                    "routes_tested": idx,
                    "total_routes": total_routes
                }
            })
            
            route_results = await orchestrator.ui_tester.test_routes(base_url, [route])
            test_results.extend(route_results)
        
        await orchestrator.ui_tester.cleanup()
        
        await emitter.emit("progress", {
            "step": 3,
            "total_steps": 5,
            "step_name": "Testing UI",
            "message": f"Completed testing {total_routes} routes",
            "progress": 100,
            "data": {
                "routes_tested": total_routes
            }
        })
        
        # Step 4: AI Analysis
        await emitter.emit("progress", {
            "step": 4,
            "total_steps": 5,
            "step_name": "AI Analysis",
            "message": "Analyzing test results with AI...",
            "progress": 0
        })
        
        analysis_results = orchestrator.ai_analyzer.analyze_test_results(
            test_results, code_scan_results
        )
        
        await emitter.emit("progress", {
            "step": 4,
            "total_steps": 5,
            "step_name": "AI Analysis",
            "message": f"Analysis complete: {analysis_results['summary']['total_bugs']} bugs, "
                      f"{analysis_results['summary']['total_errors']} errors, "
                      f"{analysis_results['summary']['total_suggestions']} suggestions",
            "progress": 100,
            "data": {
                "bugs": analysis_results['summary']['total_bugs'],
                "errors": analysis_results['summary']['total_errors'],
                "suggestions": analysis_results['summary']['total_suggestions'],
                "health_score": analysis_results['summary']['overall_health_score']
            }
        })
        
        # Step 5: Generate reports
        await emitter.emit("progress", {
            "step": 5,
            "total_steps": 5,
            "step_name": "Generating Reports",
            "message": "Creating reports...",
            "progress": 0
        })
        
        report_paths = orchestrator.report_generator.generate_report(
            analysis_results, test_results, code_scan_results, repo_info
        )
        
        await emitter.emit("progress", {
            "step": 5,
            "total_steps": 5,
            "step_name": "Generating Reports",
            "message": "Reports generated successfully",
            "progress": 100
        })
        
        # Complete
        results = {
            "success": True,
            "repository": repo_info,
            "code_scan": code_scan_results,
            "test_results": test_results,
            "analysis": analysis_results,
            "reports": report_paths
        }
        
        test_sessions[session_id]["results"] = results
        test_sessions[session_id]["status"] = "completed"
        test_sessions[session_id]["completed_at"] = datetime.now().isoformat()
        
        await emitter.emit("complete", {
            "message": "Test completed successfully",
            "results": {
                "health_score": analysis_results['summary']['overall_health_score'],
                "bugs": analysis_results['summary']['total_bugs'],
                "errors": analysis_results['summary']['total_errors'],
                "suggestions": analysis_results['summary']['total_suggestions'],
                "reports": report_paths
            }
        })
        
    except Exception as e:
        logger.error(f"Test error: {e}", exc_info=True)
        test_sessions[session_id]["status"] = "failed"
        test_sessions[session_id]["error"] = str(e)
        
        await emitter.emit("error", {
            "message": f"Test failed: {str(e)}",
            "error": str(e)
        })


@app.get("/api/test/{session_id}")
@app.get("/uiprobe/api/test/{session_id}")
async def get_test_status(session_id: str):
    """Get test session status."""
    if session_id not in test_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return test_sessions[session_id]


@app.get("/api/test/{session_id}/results")
@app.get("/uiprobe/api/test/{session_id}/results")
async def get_test_results(session_id: str):
    """Get test results."""
    if session_id not in test_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = test_sessions[session_id]
    if session["status"] != "completed":
        raise HTTPException(status_code=400, detail="Test not completed yet")
    
    return session["results"]


@app.get("/api/sessions")
@app.get("/uiprobe/api/sessions")
async def list_sessions():
    """List all test sessions."""
    return {
        "sessions": list(test_sessions.values()),
        "total": len(test_sessions)
    }


@app.get("/api/system/stats")
@app.get("/uiprobe/api/system/stats")
async def get_system_stats():
    """Get system resource statistics."""
    if not PSUTIL_AVAILABLE:
        return {
            "cpu": {
                "percent": 0,
                "cores": 0
            },
            "memory": {
                "total": 0,
                "available": 0,
                "used": 0,
                "percent": 0
            },
            "disk": {
                "total": 0,
                "used": 0,
                "free": 0,
                "percent": 0
            },
            "timestamp": datetime.now().isoformat(),
            "note": "psutil not available - metrics disabled"
        }
    
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        # Use current directory's drive on Windows, or '/' on Unix
        import platform
        if platform.system() == 'Windows':
            disk_path = os.path.splitdrive(os.getcwd())[0] + '\\' if os.path.splitdrive(os.getcwd())[0] else 'C:\\'
        else:
            disk_path = '/'
        disk = psutil.disk_usage(disk_path)
        
        return {
            "cpu": {
                "percent": cpu_percent,
                "cores": psutil.cpu_count()
            },
            "memory": {
                "total": memory.total,
                "available": memory.available,
                "used": memory.used,
                "percent": memory.percent
            },
            "disk": {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": (disk.used / disk.total) * 100
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting system stats: {e}")
        return {
            "cpu": {"percent": 0, "cores": 0},
            "memory": {"total": 0, "available": 0, "used": 0, "percent": 0},
            "disk": {"total": 0, "used": 0, "free": 0, "percent": 0},
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }


@app.get("/api/system/metrics")
@app.get("/uiprobe/api/system/metrics")
async def get_metrics():
    """Get real-time metrics for dashboard."""
    stats = await get_system_stats()
    
    return {
        "cpu_usage": stats.get("cpu", {}).get("percent", 0),
        "memory_usage": stats.get("memory", {}).get("percent", 0),
        "disk_usage": stats.get("disk", {}).get("percent", 0),
        "active_sessions": len([s for s in test_sessions.values() if s["status"] in ["starting", "running"]]),
        "total_sessions": len(test_sessions),
        "completed_today": len([s for s in test_sessions.values() 
                              if s.get("completed_at") and 
                              s["completed_at"].startswith(datetime.now().strftime("%Y-%m-%d"))]),
        "timestamp": stats.get("timestamp", datetime.now().isoformat())
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

