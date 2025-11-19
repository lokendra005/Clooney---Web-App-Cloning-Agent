"""
Task endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import date, datetime
from app.core.database import get_db
from app.models.task import Task
from app.models.project import Project
from app.models.workspace import Workspace
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse

router = APIRouter()


@router.get("/", response_model=List[TaskResponse])
async def get_tasks(
    workspace: Optional[UUID] = Query(None, description="Filter by workspace ID"),
    project: Optional[UUID] = Query(None, description="Filter by project ID"),
    assignee: Optional[UUID] = Query(None, description="Filter by assignee ID"),
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    due_on: Optional[date] = Query(None, description="Filter by due date"),
    limit: int = Query(100, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get list of tasks"""
    query = db.query(Task)
    
    if workspace:
        query = query.filter(Task.workspace_id == workspace)
    
    if project:
        query = query.filter(Task.project_id == project)
    
    if assignee:
        query = query.filter(Task.assignee_id == assignee)
    
    if completed is not None:
        query = query.filter(Task.completed == completed)
    
    if due_on:
        query = query.filter(Task.due_on == due_on)
    
    tasks = query.offset(offset).limit(limit).all()
    return tasks


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: UUID, db: Session = Depends(get_db)):
    """Get task by ID"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/", response_model=TaskResponse, status_code=201)
async def create_task(task_data: TaskCreate, db: Session = Depends(get_db)):
    """Create a new task"""
    # Verify workspace exists
    workspace = db.query(Workspace).filter(Workspace.id == task_data.workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    
    # Verify project exists if provided
    if task_data.project_id:
        project = db.query(Project).filter(Project.id == task_data.project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
    
    import uuid
    gid = task_data.gid or str(uuid.uuid4())
    
    task = Task(
        gid=gid,
        name=task_data.name,
        notes=task_data.notes,
        completed=task_data.completed,
        due_on=task_data.due_on,
        due_at=task_data.due_at,
        start_on=task_data.start_on,
        assignee_status=task_data.assignee_status,
        priority=task_data.priority,
        tags=task_data.tags,
        custom_fields=task_data.custom_fields,
        followers=task_data.followers,
        workspace_id=task_data.workspace_id,
        project_id=task_data.project_id,
        section_id=task_data.section_id,
        parent_id=task_data.parent_id,
        assignee_id=task_data.assignee_id
    )
    
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    db: Session = Depends(get_db)
):
    """Update a task"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    update_data = task_data.model_dump(exclude_unset=True)
    
    # Handle completion status change
    if "completed" in update_data:
        if update_data["completed"] and not task.completed:
            # Task is being marked as completed
            task.completed_at = datetime.utcnow()
        elif not update_data["completed"] and task.completed:
            # Task is being uncompleted
            task.completed_at = None
    
    for field, value in update_data.items():
        setattr(task, field, value)
    
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=204)
async def delete_task(task_id: UUID, db: Session = Depends(get_db)):
    """Delete a task"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db.delete(task)
    db.commit()
    return None


