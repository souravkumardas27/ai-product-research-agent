"""
FastAPI Web Server with REST endpoints and real-time progress updates.
Provides HTTP API for the multi-agent research system.
"""

import asyncio
import json
from typing import Any, Dict, Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn

from .config import settings, get_logger, validate_config
from .orchestrator import orchestrator
from .memory import session_service, memory_bank

logger = get_logger(__name__)


# Pydantic models
class ResearchRequest(BaseModel):
    """Research request model."""
    product_idea: str = Field(..., description="Product idea to research")
    product_type: str = Field(default="SaaS", description="Product type")
    target_market: str = Field(default="SMB", description="Target market")
    enable_refinement: bool = Field(default=False, description="Enable research loop")


class ResearchResponse(BaseModel):
    """Research response model."""
    session_id: str
    status: str
    message: str


# Create FastAPI app
app = FastAPI(
    title="AI Product Research & Prototype Builder",
    description="Multi-agent system for product research and analysis",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for frontend
try:
    app.mount("/static", StaticFiles(directory="frontend"), name="static")
except:
    logger.warning("Frontend directory not found, static files not mounted")


# In-memory storage for async task results
task_results: Dict[str, Any] = {}


@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    logger.info("API server starting up")
    
    try:
        validate_config()
        logger.info("Configuration validated successfully")
    except ValueError as e:
        logger.error(f"Configuration validation failed", error=str(e))


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler."""
    logger.info("API server shutting down")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "AI Product Research & Prototype Builder",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    metrics = orchestrator.get_metrics()
    
    return {
        "status": "healthy",
        "metrics": metrics
    }


@app.post("/api/research", response_model=ResearchResponse)
async def start_research(
    request: ResearchRequest,
    background_tasks: BackgroundTasks
):
    """
    Start research workflow in background.
    
    Returns session ID for tracking progress.
    """
    logger.info(f"Research request received", product=request.product_idea)
    
    try:
        # Create session
        session_id = session_service.create_session(
            metadata={
                "product_idea": request.product_idea,
                "product_type": request.product_type,
                "target_market": request.target_market
            }
        )
        
        # Start background task
        background_tasks.add_task(
            execute_research_task,
            session_id=session_id,
            request=request
        )
        
        return ResearchResponse(
            session_id=session_id,
            status="started",
            message="Research workflow started"
        )
        
    except Exception as e:
        logger.error(f"Failed to start research", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


async def execute_research_task(session_id: str, request: ResearchRequest):
    """Execute research workflow as background task."""
    try:
        logger.info(f"Executing research task", session_id=session_id)
        
        # Update session status
        session_service.update_session_state(
            session_id,
            {"status": "running", "progress": 0}
        )
        
        # Execute workflow
        results = await orchestrator.execute_research_workflow(
            product_idea=request.product_idea,
            product_type=request.product_type,
            target_market=request.target_market,
            enable_refinement=request.enable_refinement,
            session_id=session_id
        )
        
        # Store results
        task_results[session_id] = results
        
        # Update session
        session_service.update_session_state(
            session_id,
            {"status": "completed", "progress": 100, "results": results}
        )
        
        logger.info(f"Research task completed", session_id=session_id)
        
    except Exception as e:
        logger.error(f"Research task failed", session_id=session_id, error=str(e))
        
        session_service.update_session_state(
            session_id,
            {"status": "failed", "error": str(e)}
        )


@app.get("/api/research/{session_id}/status")
async def get_research_status(session_id: str):
    """Get research workflow status."""
    session = session_service.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session_id,
        "status": session.state.get("status", "unknown"),
        "progress": session.state.get("progress", 0),
        "phase": session.state.get("phase", "initializing")
    }


@app.get("/api/research/{session_id}/results")
async def get_research_results(session_id: str):
    """Get research workflow results."""
    # Check session
    session = session_service.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Check if completed
    if session.state.get("status") != "completed":
        raise HTTPException(
            status_code=400,
            detail="Research not completed yet"
        )
    
    # Get results
    results = task_results.get(session_id)
    
    if not results:
        results = session.state.get("results")
    
    if not results:
        raise HTTPException(status_code=404, detail="Results not found")
    
    return results


@app.get("/api/research/{session_id}/stream")
async def stream_research_progress(session_id: str):
    """
    Stream research progress updates using Server-Sent Events.
    """
    async def event_generator():
        """Generate SSE events for progress updates."""
        while True:
            session = session_service.get_session(session_id)
            
            if not session:
                yield f"data: {json.dumps({'error': 'Session not found'})}\n\n"
                break
            
            status = session.state.get("status", "unknown")
            progress = session.state.get("progress", 0)
            phase = session.state.get("phase", "initializing")
            
            # Send update
            yield f"data: {json.dumps({'status': status, 'progress': progress, 'phase': phase})}\n\n"
            
            # Check if completed or failed
            if status in ["completed", "failed"]:
                break
            
            # Wait before next update
            await asyncio.sleep(2)
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )


@app.get("/api/metrics")
async def get_metrics():
    """Get system metrics."""
    return orchestrator.get_metrics()


@app.get("/api/memory/stats")
async def get_memory_stats():
    """Get memory bank statistics."""
    return memory_bank.get_stats()


@app.delete("/api/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a session."""
    success = session_service.delete_session(session_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Clean up task results
    if session_id in task_results:
        del task_results[session_id]
    
    return {"message": "Session deleted"}


def start_server():
    """Start the FastAPI server."""
    logger.info(
        f"Starting API server",
        host=settings.api_host,
        port=settings.api_port
    )
    
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower()
    )


if __name__ == "__main__":
    start_server()
