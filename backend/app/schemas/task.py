"""
Task schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from uuid import UUID


class TaskBase(BaseModel):
    """Base task schema"""
    name: str = Field(..., min_length=1, max_length=500)
    notes: Optional[str] = None
    completed: bool = False
    due_on: Optional[date] = None
    due_at: Optional[datetime] = None
    start_on: Optional[date] = None
    assignee_status: Optional[str] = Field(None, pattern="^(upcoming|later|new|today|inbox)$")
    priority: Optional[str] = Field(None, pattern="^(high|medium|low)$")
    tags: Optional[List[Dict[str, Any]]] = None
    custom_fields: Optional[List[Dict[str, Any]]] = None
    followers: Optional[List[str]] = None


class TaskCreate(TaskBase):
    """Schema for creating a task"""
    gid: Optional[str] = None
    workspace_id: UUID
    project_id: Optional[UUID] = None
    section_id: Optional[UUID] = None
    parent_id: Optional[UUID] = None
    assignee_id: Optional[UUID] = None


class TaskUpdate(BaseModel):
    """Schema for updating a task"""
    name: Optional[str] = Field(None, min_length=1, max_length=500)
    notes: Optional[str] = None
    completed: Optional[bool] = None
    due_on: Optional[date] = None
    due_at: Optional[datetime] = None
    start_on: Optional[date] = None
    assignee_id: Optional[UUID] = None
    assignee_status: Optional[str] = Field(None, pattern="^(upcoming|later|new|today|inbox)$")
    parent_id: Optional[UUID] = None
    project_id: Optional[UUID] = None
    section_id: Optional[UUID] = None
    priority: Optional[str] = Field(None, pattern="^(high|medium|low)$")
    tags: Optional[List[Dict[str, Any]]] = None
    custom_fields: Optional[List[Dict[str, Any]]] = None
    followers: Optional[List[str]] = None


class TaskResponse(TaskBase):
    """Schema for task response"""
    id: UUID
    gid: str
    workspace_id: UUID
    project_id: Optional[UUID] = None
    section_id: Optional[UUID] = None
    parent_id: Optional[UUID] = None
    assignee_id: Optional[UUID] = None
    completed_by_id: Optional[UUID] = None
    completed_at: Optional[datetime] = None
    num_subtasks: int = 0
    num_likes: int = 0
    num_comments: int = 0
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


