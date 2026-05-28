"""
Main FastAPI application for CI/CD Healing Agent.
"""
from fastapi import FastAPI, Request, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import os
from typing import Dict, Any, List
import json
import asyncio

from database import Database
from orchestrator.state_machine import StateMachine
from orchestrator.event_handler import EventHandler
from github_client import GitHubClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="CI/CD Healing Agent",
    description="Autonomous multi-agent system for CI/CD failure detection and fixing",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
db = Database()
state_machine = StateMachine(db)
github_client = GitHubClient(token=os.getenv('GITHUB_TOKEN'))
event_handler = EventHandler(db, github_client, state_machine)

# WebSocket connections for live updates
active_connections: List[WebSocket] = []

@app.on_event("startup")
async def startup_event():
    """Initialize on startup."""
    logger.info("CI/CD Healing Agent started")
    logger.info(f"Database initialized at: {db.db_path}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("CI/CD Healing Agent shutting down")

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "CI/CD Healing Agent",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}

@app.post("/webhook/github")
async def github_webhook(request: Request):
    """Handle GitHub webhook events."""
    try:
        # Get event type and payload
        event_type = request.headers.get('X-GitHub-Event', '')
        payload = await request.json()
        
        logger.info(f"Received GitHub webhook: {event_type}")
        
        # Process webhook
        result = await event_handler.handle_webhook(event_type, payload)
        
        # Broadcast to WebSocket connections
        await broadcast_update({
            'type': 'webhook_received',
            'event_type': event_type,
            'result': result
        })
        
        return JSONResponse(content=result)
    
    except Exception as e:
        logger.error(f"Error processing webhook: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/runs")
async def get_runs(limit: int = 100):
    """Get all pipeline runs."""
    runs = db.get_all_runs(limit=limit)
    return {"runs": runs}

@app.get("/api/runs/{run_id}")
async def get_run(run_id: str):
    """Get specific pipeline run."""
    run = db.get_pipeline_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Get related data
    logs = db.get_agent_logs(run_id)
    fixes = db.get_fixes(run_id)
    
    # Get PR info
    prs = []
    # Note: Would need to add method to get PRs by run_id
    
    return {
        "run": run,
        "logs": logs,
        "fixes": fixes,
        "pull_requests": prs
    }

@app.get("/api/runs/{run_id}/logs")
async def get_run_logs(run_id: str):
    """Get agent logs for a run."""
    logs = db.get_agent_logs(run_id)
    return {"logs": logs}

@app.get("/api/runs/{run_id}/fixes")
async def get_run_fixes(run_id: str):
    """Get fixes for a run."""
    fixes = db.get_fixes(run_id)
    return {"fixes": fixes}

@app.get("/api/stats")
async def get_stats():
    """Get overall statistics."""
    runs = db.get_all_runs(limit=1000)
    
    total_runs = len(runs)
    completed = sum(1 for r in runs if r['status'] == 'completed')
    failed = sum(1 for r in runs if r['status'] == 'failed')
    active = sum(1 for r in runs if r['status'] == 'active')
    
    success_rate = (completed / total_runs * 100) if total_runs > 0 else 0
    
    return {
        "total_runs": total_runs,
        "completed": completed,
        "failed": failed,
        "active": active,
        "success_rate": round(success_rate, 2)
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for live updates."""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Keep connection alive and wait for messages
            data = await websocket.receive_text()
            # Echo back (or process commands)
            await websocket.send_json({"type": "pong", "message": data})
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info("WebSocket client disconnected")

async def broadcast_update(message: Dict[str, Any]):
    """Broadcast update to all WebSocket connections."""
    if not active_connections:
        return
    
    disconnected = []
    for connection in active_connections:
        try:
            await connection.send_json(message)
        except Exception as e:
            logger.error(f"Error sending WebSocket message: {e}")
            disconnected.append(connection)
    
    # Remove disconnected clients
    for conn in disconnected:
        if conn in active_connections:
            active_connections.remove(conn)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

