"""
Section schemas
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class SectionBase(BaseModel):
    """Base section schema"""
    name: str = Field(..., min_length=1, max_length=255)


class SectionCreate(SectionBase):
    """Schema for creating a section"""
    gid: Optional[str] = None
    project_id: UUID
    position: int = 0


class SectionUpdate(BaseModel):
    """Schema for updating a section"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    position: Optional[int] = None


class SectionResponse(SectionBase):
    """Schema for section response"""
    id: UUID
    gid: str
    project_id: UUID
    position: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


