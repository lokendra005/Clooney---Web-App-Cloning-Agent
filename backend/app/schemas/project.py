"""
Project schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from uuid import UUID


class ProjectBase(BaseModel):
    """Base project schema"""
    name: str = Field(..., min_length=1, max_length=255)
    notes: Optional[str] = None
    color: Optional[str] = None
    default_view: str = Field(default="board", pattern="^(board|list|calendar|timeline)$")
    archived: bool = False
    public: bool = False
    due_date: Optional[datetime] = None
    start_on: Optional[date] = None
    current_status: Optional[str] = None


class ProjectCreate(ProjectBase):
    """Schema for creating a project"""
    gid: Optional[str] = None
    workspace_id: UUID
    owner_id: Optional[UUID] = None


class ProjectUpdate(BaseModel):
    """Schema for updating a project"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    notes: Optional[str] = None
    color: Optional[str] = None
    default_view: Optional[str] = Field(None, pattern="^(board|list|calendar|timeline)$")
    archived: Optional[bool] = None
    public: Optional[bool] = None
    due_date: Optional[datetime] = None
    start_on: Optional[date] = None
    current_status: Optional[str] = None
    owner_id: Optional[UUID] = None


class ProjectResponse(ProjectBase):
    """Schema for project response"""
    id: UUID
    gid: str
    workspace_id: UUID
    owner_id: Optional[UUID] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


