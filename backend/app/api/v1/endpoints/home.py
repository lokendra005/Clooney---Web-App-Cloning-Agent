"""
Home page endpoints (dashboard data)
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from datetime import date, datetime, timedelta
from app.core.database import get_db
from app.models.task import Task
from app.models.project import Project
from app.models.workspace import Workspace
from app.schemas.task import TaskResponse
from app.schemas.project import ProjectResponse
from pydantic import BaseModel


class HomeDashboardResponse(BaseModel):
    """Home dashboard response"""
    my_tasks: List[TaskResponse]
    upcoming_tasks: List[TaskResponse]
    today_tasks: List[TaskResponse]
    overdue_tasks: List[TaskResponse]
    recent_projects: List[ProjectResponse]
    workspace_count: int
    project_count: int
    task_count: int


router = APIRouter()


@router.get("/", response_model=HomeDashboardResponse)
async def get_home_dashboard(
    workspace: Optional[UUID] = Query(None, description="Filter by workspace ID"),
    assignee: Optional[UUID] = Query(None, description="Filter by assignee ID"),
    db: Session = Depends(get_db)
):
    """Get home dashboard data"""
    # In real implementation, assignee would come from authentication
    # For now, use provided assignee or first user
    
    query_base = db.query(Task)
    
    if workspace:
        query_base = query_base.filter(Task.workspace_id == workspace)
    
    if assignee:
        query_base = query_base.filter(Task.assignee_id == assignee)
    
    # My tasks (assigned to user, not completed)
    my_tasks = query_base.filter(
        Task.completed == False
    ).order_by(Task.created_at.desc()).limit(10).all()
    
    # Upcoming tasks (due in next 7 days)
    upcoming_date = date.today() + timedelta(days=7)
    upcoming_tasks = query_base.filter(
        Task.completed == False,
        Task.due_on.isnot(None),
        Task.due_on <= upcoming_date,
        Task.due_on >= date.today()
    ).order_by(Task.due_on).limit(10).all()
    
    # Today's tasks
    today_tasks = query_base.filter(
        Task.completed == False,
        Task.due_on == date.today()
    ).order_by(Task.created_at.desc()).limit(10).all()
    
    # Overdue tasks
    overdue_tasks = query_base.filter(
        Task.completed == False,
        Task.due_on.isnot(None),
        Task.due_on < date.today()
    ).order_by(Task.due_on).limit(10).all()
    
    # Recent projects
    project_query = db.query(Project).filter(Project.archived == False)
    if workspace:
        project_query = project_query.filter(Project.workspace_id == workspace)
    
    recent_projects = project_query.order_by(
        Project.updated_at.desc()
    ).limit(10).all()
    
    # Counts
    workspace_count = db.query(Workspace).filter(Workspace.is_active == True).count()
    
    project_query_count = db.query(Project).filter(Project.archived == False)
    if workspace:
        project_query_count = project_query_count.filter(Project.workspace_id == workspace)
    project_count = project_query_count.count()
    
    task_query_count = db.query(Task)
    if workspace:
        task_query_count = task_query_count.filter(Task.workspace_id == workspace)
    if assignee:
        task_query_count = task_query_count.filter(Task.assignee_id == assignee)
    task_count = task_query_count.count()
    
    return HomeDashboardResponse(
        my_tasks=my_tasks,
        upcoming_tasks=upcoming_tasks,
        today_tasks=today_tasks,
        overdue_tasks=overdue_tasks,
        recent_projects=recent_projects,
        workspace_count=workspace_count,
        project_count=project_count,
        task_count=task_count
    )


