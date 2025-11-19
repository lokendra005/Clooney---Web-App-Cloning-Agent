"""
Project model
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class Project(Base):
    """Project model representing Asana projects"""
    __tablename__ = "projects"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    gid = Column(String, unique=True, nullable=False, index=True)  # Asana GID
    name = Column(String, nullable=False)
    notes = Column(Text, nullable=True)
    color = Column(String, nullable=True)
    default_view = Column(String, default="board")
    archived = Column(Boolean, default=False)
    public = Column(Boolean, default=False)
    due_date = Column(DateTime(timezone=True), nullable=True)
    start_on = Column(DateTime(timezone=True), nullable=True)
    current_status = Column(Text, nullable=True)
    current_status_update = Column(JSONB, nullable=True)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    owner = relationship("User", foreign_keys=[owner_id])
    workspace = relationship("Workspace", foreign_keys=[workspace_id])
    tasks = relationship("Task", back_populates="project")
    sections = relationship("Section", back_populates="project", cascade="all, delete-orphan")


