# Backend Main Application - Todo Chatbot Phase 5
# [Task]: T-002 - Create FastAPI application structure
# [From]: speckit.specify §3.1.8, speckit.plan §4.1

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
import structlog
from datetime import datetime
from typing import Dict, Any
import os

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.add_log_level,
        structlog.processors.JSONRenderer()
    ]
)
logger = structlog.get_logger()

# Initialize FastAPI app
app = FastAPI(
    title="Todo Chatbot API",
    description="Event-driven Todo application with conversational AI",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on environment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dapr configuration
DAPR_HOST = os.getenv("DAPR_HOST", "localhost")
DAPR_HTTP_PORT = os.getenv("DAPR_HTTP_PORT", "3500")
DAPR_BASE_URL = f"http://{DAPR_HOST}:{DAPR_HTTP_PORT}"


# Health Endpoints (REQ-1304)
@app.get("/health")
async def health_check():
    """
    Liveness probe - checks if service is alive
    [Task]: T-003 - Implement health endpoints
    [From]: speckit.specify §3.6
    """
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.get("/ready")
async def readiness_check():
    """
    Readiness probe - checks if service is ready to accept traffic
    Verifies Dapr sidecar connectivity
    [Task]: T-003 - Implement health endpoints
    [From]: speckit.specify §3.6
    """
    try:
        # Check Dapr sidecar health
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{DAPR_BASE_URL}/v1.0/healthz",
                timeout=2.0
            )
            
            if response.status_code == 200:
                return {
                    "status": "ready",
                    "dapr": "connected",
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                return JSONResponse(
                    status_code=503,
                    content={
                        "status": "not_ready",
                        "dapr": "unhealthy",
                        "timestamp": datetime.utcnow().isoformat()
                    }
                )
    except Exception as e:
        logger.error("readiness_check_failed", error=str(e))
        return JSONResponse(
            status_code=503,
            content={
                "status": "not_ready",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )


# Dapr Pub/Sub subscription endpoint
@app.get("/dapr/subscribe")
async def dapr_subscribe():
    """
    Dapr subscription endpoint
    Defines which topics this service subscribes to
    [Task]: T-004 - Configure Dapr subscriptions
    [From]: speckit.specify §3.2.1
    """
    subscriptions = []
    
    # Subscribe to task-events for audit logging
    subscriptions.append({
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/events/task"
    })
    
    logger.info("dapr_subscriptions_registered", count=len(subscriptions))
    return subscriptions


# Event handlers
@app.post("/events/task")
async def handle_task_event(request: Request):
    """
    Handle task events from Kafka
    [Task]: T-005 - Implement event handler
    [From]: speckit.specify §3.2.1
    """
    try:
        event = await request.json()
        
        logger.info(
            "task_event_received",
            extra={
                "event_type": event.get("event_type"),
                "task_id": event.get("task_id"),
                "user_id": event.get("user_id")
            }
        )
        
        # Process event (audit logging, etc.)
        # TODO: Implement actual event processing logic
        
        return {"status": "SUCCESS"}
    
    except Exception as e:
        logger.error("task_event_processing_failed", error=str(e))
        return JSONResponse(
            status_code=500,
            content={"status": "RETRY", "error": str(e)}
        )


# Dapr Jobs API callback endpoint
@app.post("/api/jobs/trigger")
async def handle_job_trigger(request: Request):
    """
    Dapr Jobs API callback for scheduled reminders
    [Task]: T-006 - Implement Dapr Jobs callback
    [From]: speckit.specify §3.3 (REQ-903)
    """
    try:
        job_data = await request.json()
        
        logger.info(
            "job_triggered",
            extra={
                "job_type": job_data.get("data", {}).get("type"),
                "task_id": job_data.get("data", {}).get("task_id")
            }
        )
        
        # Publish reminder event to Kafka via Dapr
        if job_data.get("data", {}).get("type") == "reminder":
            await publish_reminder_event(job_data["data"])
        
        return {"status": "SUCCESS"}
    
    except Exception as e:
        logger.error("job_trigger_failed", error=str(e))
        return JSONResponse(
            status_code=500,
            content={"status": "RETRY", "error": str(e)}
        )


async def publish_reminder_event(data: Dict[str, Any]):
    """
    Publish reminder event to Kafka via Dapr Pub/Sub
    [Task]: T-007 - Implement Dapr Pub/Sub publisher
    [From]: speckit.specify §3.3 (REQ-901)
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DAPR_BASE_URL}/v1.0/publish/kafka-pubsub/reminders",
                json={
                    "task_id": data.get("task_id"),
                    "user_id": data.get("user_id"),
                    "type": "reminder.due",
                    "timestamp": datetime.utcnow().isoformat()
                },
                timeout=5.0
            )
            
            if response.status_code in [200, 204]:
                logger.info(
                    "reminder_event_published",
                    extra={
                        "task_id": data.get("task_id"),
                        "user_id": data.get("user_id")
                    }
                )
            else:
                logger.error(
                    "reminder_event_publish_failed",
                    status_code=response.status_code,
                    response=response.text
                )
    
    except Exception as e:
        logger.error("publish_reminder_event_error", error=str(e))
        raise


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Todo Chatbot API",
        "version": "1.0.0",
        "status": "running"
    }


# Application startup event
@app.on_event("startup")
async def startup_event():
    """Initialize resources on startup"""
    logger.info("application_startup", service="todo-chatbot-api")


# Application shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup resources on shutdown"""
    logger.info("application_shutdown", service="todo-chatbot-api")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )