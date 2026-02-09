# MCP Tools - Task Operations
# [Task]: T-009 - Implement MCP tools for task management
# [From]: speckit.specify §3.1.8 (REQ-702)

import httpx
import structlog
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
import os

logger = structlog.get_logger()

# Dapr configuration
DAPR_HOST = os.getenv("DAPR_HOST", "localhost")
DAPR_HTTP_PORT = os.getenv("DAPR_HTTP_PORT", "3500")
DAPR_BASE_URL = f"http://{DAPR_HOST}:{DAPR_HTTP_PORT}"


# Pydantic models for validation
class Task(BaseModel):
    """Task model"""
    id: Optional[int] = None
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    priority: str = Field(default="none", pattern="^(high|medium|low|none)$")
    tags: List[str] = Field(default_factory=list)
    due_date: Optional[str] = None  # ISO 8601 format
    recurring: Optional[str] = None  # daily|weekly|monthly|custom
    recurrence_pattern: Optional[str] = None
    status: str = Field(default="pending", pattern="^(pending|completed)$")
    user_id: str
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class TaskFilter(BaseModel):
    """Filter options for listing tasks"""
    status: Optional[str] = "pending"
    priority: Optional[str] = None
    tags: Optional[List[str]] = None
    search: Optional[str] = None
    sort_by: str = "created_at"
    sort_order: str = "desc"


# Dapr Pub/Sub helper
async def publish_event(topic: str, event_type: str, task_data: Dict[str, Any]):
    """
    Publish event to Kafka via Dapr Pub/Sub
    [Task]: T-010 - Implement event publisher
    [From]: speckit.specify §3.2.1 (REQ-801)
    """
    event = {
        "event_type": event_type,
        "task_id": task_data.get("id"),
        "task_data": task_data,
        "user_id": task_data.get("user_id"),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DAPR_BASE_URL}/v1.0/publish/kafka-pubsub/{topic}",
                json=event,
                timeout=5.0
            )
            
            if response.status_code in [200, 204]:
                logger.info(
                    "event_published",
                    extra={
                        "topic": topic,
                        "event_type": event_type,
                        "task_id": task_data.get("id")
                    }
                )
            else:
                logger.error(
                    "event_publish_failed",
                    status_code=response.status_code,
                    response=response.text
                )
                raise Exception(f"Failed to publish event: {response.status_code}")
    
    except Exception as e:
        logger.error("publish_event_error", error=str(e))
        raise


# Dapr State Store helper
async def save_task_state(task: Dict[str, Any]):
    """
    Save task to Dapr State Store (PostgreSQL)
    [Task]: T-011 - Implement state management
    [From]: speckit.specify §3.3 (REQ-902)
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DAPR_BASE_URL}/v1.0/state/statestore",
                json=[{
                    "key": f"task:{task['id']}",
                    "value": task
                }],
                timeout=5.0
            )
            
            if response.status_code in [200, 204]:
                logger.info("task_state_saved", task_id=task["id"])
            else:
                logger.error(
                    "task_state_save_failed",
                    status_code=response.status_code
                )
                raise Exception(f"Failed to save state: {response.status_code}")
    
    except Exception as e:
        logger.error("save_task_state_error", error=str(e))
        raise


async def get_task_state(task_id: int) -> Optional[Dict[str, Any]]:
    """Get task from Dapr State Store"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{DAPR_BASE_URL}/v1.0/state/statestore/task:{task_id}",
                timeout=5.0
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 204:
                return None
            else:
                raise Exception(f"Failed to get state: {response.status_code}")
    
    except Exception as e:
        logger.error("get_task_state_error", error=str(e))
        raise


async def schedule_reminder(task_id: int, due_date: str, user_id: str):
    """
    Schedule reminder using Dapr Jobs API
    [Task]: T-012 - Implement reminder scheduling
    [From]: speckit.specify §3.3 (REQ-903)
    """
    try:
        # Calculate reminder time (1 hour before due date)
        from dateutil import parser
        due_dt = parser.isoparse(due_date)
        from datetime import timedelta
        remind_dt = due_dt - timedelta(hours=1)
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DAPR_BASE_URL}/v1.0-alpha1/jobs/reminder-task-{task_id}",
                json={
                    "dueTime": remind_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "data": {
                        "task_id": task_id,
                        "user_id": user_id,
                        "type": "reminder"
                    }
                },
                timeout=5.0
            )
            
            if response.status_code in [200, 204]:
                logger.info(
                    "reminder_scheduled",
                    task_id=task_id,
                    remind_at=remind_dt.isoformat()
                )
            else:
                logger.error(
                    "reminder_schedule_failed",
                    status_code=response.status_code
                )
    
    except Exception as e:
        logger.error("schedule_reminder_error", error=str(e))
        # Don't fail task creation if reminder scheduling fails
        pass


# MCP Tool: create_task
async def create_task(
    title: str,
    description: Optional[str] = None,
    priority: str = "none",
    tags: Optional[List[str]] = None,
    due_date: Optional[str] = None,
    recurring: Optional[str] = None,
    recurrence_pattern: Optional[str] = None,
    user_id: str = "default_user"
) -> Dict[str, Any]:
    """
    Create a new task
    [Task]: T-013 - Implement create_task MCP tool
    [From]: speckit.specify §3.1.1 (REQ-001)
    
    Args:
        title: Task title (required)
        description: Task description (optional)
        priority: Priority level (high|medium|low|none)
        tags: List of tags
        due_date: Due date in ISO 8601 format
        recurring: Recurrence pattern (daily|weekly|monthly|custom)
        recurrence_pattern: Custom cron expression if recurring=custom
        user_id: User identifier
    
    Returns:
        Created task with ID
    """
    try:
        # Generate task ID (in production, use DB sequence or UUID)
        import random
        task_id = random.randint(1000, 9999)
        
        # Create task object
        task = {
            "id": task_id,
            "title": title,
            "description": description,
            "priority": priority,
            "tags": tags or [],
            "due_date": due_date,
            "recurring": recurring,
            "recurrence_pattern": recurrence_pattern,
            "status": "pending",
            "user_id": user_id,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Validate task
        Task(**task)
        
        # Save to Dapr State Store
        await save_task_state(task)
        
        # Publish task-created event to Kafka
        await publish_event("task-events", "created", task)
        
        # Schedule reminder if due date set
        if due_date:
            await schedule_reminder(task_id, due_date, user_id)
        
        logger.info(
            "task_created",
            extra={
                "task_id": task_id,
                "user_id": user_id,
                "priority": priority,
                "has_due_date": due_date is not None
            }
        )
        
        return {
            "success": True,
            "task": task,
            "message": f"Task created: {title} (ID: {task_id})"
        }
    
    except Exception as e:
        logger.error("create_task_error", error=str(e))
        return {
            "success": False,
            "error": str(e)
        }


# MCP Tool: list_tasks
async def list_tasks(
    user_id: str = "default_user",
    status: Optional[str] = "pending",
    priority: Optional[str] = None,
    tags: Optional[List[str]] = None,
    search: Optional[str] = None
) -> Dict[str, Any]:
    """
    List tasks with filters
    [Task]: T-014 - Implement list_tasks MCP tool
    [From]: speckit.specify §3.1.2, §3.1.5 (REQ-002, REQ-301, REQ-401)
    """
    try:
        # TODO: In production, query from database via Dapr State Store
        # For now, return mock data
        
        logger.info(
            "list_tasks_called",
            extra={
                "user_id": user_id,
                "status": status,
                "priority": priority,
                "tags": tags
            }
        )
        
        return {
            "success": True,
            "tasks": [],
            "count": 0,
            "filters": {
                "status": status,
                "priority": priority,
                "tags": tags,
                "search": search
            }
        }
    
    except Exception as e:
        logger.error("list_tasks_error", error=str(e))
        return {
            "success": False,
            "error": str(e)
        }


# MCP Tool: update_task
async def update_task(
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    priority: Optional[str] = None,
    tags: Optional[List[str]] = None,
    due_date: Optional[str] = None,
    user_id: str = "default_user"
) -> Dict[str, Any]:
    """
    Update an existing task
    [Task]: T-015 - Implement update_task MCP tool
    [From]: speckit.specify §3.1.1 (REQ-005)
    """
    try:
        # Get existing task
        task = await get_task_state(task_id)
        
        if not task:
            return {
                "success": False,
                "error": f"Task {task_id} not found"
            }
        
        # Update fields
        if title is not None:
            task["title"] = title
        if description is not None:
            task["description"] = description
        if priority is not None:
            task["priority"] = priority
        if tags is not None:
            task["tags"] = tags
        if due_date is not None:
            task["due_date"] = due_date
            # Reschedule reminder
            await schedule_reminder(task_id, due_date, user_id)
        
        task["updated_at"] = datetime.utcnow().isoformat()
        
        # Save to state store
        await save_task_state(task)
        
        # Publish task-updated event
        await publish_event("task-events", "updated", task)
        
        logger.info("task_updated", task_id=task_id)
        
        return {
            "success": True,
            "task": task,
            "message": f"Task {task_id} updated"
        }
    
    except Exception as e:
        logger.error("update_task_error", error=str(e))
        return {
            "success": False,
            "error": str(e)
        }


# MCP Tool: complete_task
async def complete_task(
    task_id: int,
    user_id: str = "default_user"
) -> Dict[str, Any]:
    """
    Mark task as completed
    [Task]: T-016 - Implement complete_task MCP tool
    [From]: speckit.specify §3.1.1 (REQ-003)
    """
    try:
        # Get existing task
        task = await get_task_state(task_id)
        
        if not task:
            return {
                "success": False,
                "error": f"Task {task_id} not found"
            }
        
        # Update status
        task["status"] = "completed"
        task["updated_at"] = datetime.utcnow().isoformat()
        
        # Save to state store
        await save_task_state(task)
        
        # Publish task-completed event
        await publish_event("task-events", "completed", task)
        
        logger.info("task_completed", task_id=task_id)
        
        return {
            "success": True,
            "task": task,
            "message": f"Task {task_id} marked as completed"
        }
    
    except Exception as e:
        logger.error("complete_task_error", error=str(e))
        return {
            "success": False,
            "error": str(e)
        }


# MCP Tool: delete_task
async def delete_task(
    task_id: int,
    user_id: str = "default_user"
) -> Dict[str, Any]:
    """
    Delete a task
    [Task]: T-017 - Implement delete_task MCP tool
    [From]: speckit.specify §3.1.1 (REQ-004)
    """
    try:
        # Get existing task
        task = await get_task_state(task_id)
        
        if not task:
            return {
                "success": False,
                "error": f"Task {task_id} not found"
            }
        
        # Delete from state store
        async with httpx.AsyncClient() as client:
            await client.delete(
                f"{DAPR_BASE_URL}/v1.0/state/statestore/task:{task_id}",
                timeout=5.0
            )
        
        # Publish task-deleted event
        await publish_event("task-events", "deleted", task)
        
        logger.info("task_deleted", task_id=task_id)
        
        return {
            "success": True,
            "message": f"Task {task_id} deleted"
        }
    
    except Exception as e:
        logger.error("delete_task_error", error=str(e))
        return {
            "success": False,
            "error": str(e)
        }


# Export all tools
MCP_TOOLS = {
    "create_task": create_task,
    "list_tasks": list_tasks,
    "update_task": update_task,
    "complete_task": complete_task,
    "delete_task": delete_task
}