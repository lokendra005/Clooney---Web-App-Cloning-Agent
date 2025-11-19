"""
Workspace schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class WorkspaceBase(BaseModel):
    """Base workspace schema"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    is_organization: bool = False


class WorkspaceCreate(WorkspaceBase):
    """Schema for creating a workspace"""
    gid: Optional[str] = None


class WorkspaceUpdate(BaseModel):
    """Schema for updating a workspace"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    is_organization: Optional[bool] = None
    is_active: Optional[bool] = None


class WorkspaceResponse(WorkspaceBase):
    """Schema for workspace response"""
    id: UUID
    gid: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


