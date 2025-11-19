"""
Task model
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey, Integer, Numeric
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class Task(Base):
    """Task model representing Asana tasks"""
    __tablename__ = "tasks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    gid = Column(String, unique=True, nullable=False, index=True)  # Asana GID
    name = Column(String, nullable=False)
    notes = Column(Text, nullable=True)
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    due_on = Column(DateTime(timezone=True), nullable=True)
    due_at = Column(DateTime(timezone=True), nullable=True)
    start_on = Column(DateTime(timezone=True), nullable=True)
    assignee_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    assignee_status = Column(String, nullable=True)  # upcoming, later, new, today, inbox
    completed_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    parent_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id"), nullable=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=True)
    section_id = Column(UUID(as_uuid=True), ForeignKey("sections.id"), nullable=True)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)
    num_subtasks = Column(Integer, default=0)
    num_likes = Column(Integer, default=0)
    num_comments = Column(Integer, default=0)
    priority = Column(String, nullable=True)  # high, medium, low
    tags = Column(JSONB, nullable=True)
    custom_fields = Column(JSONB, nullable=True)
    followers = Column(JSONB, nullable=True)  # Array of user GIDs
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    assignee = relationship("User", foreign_keys=[assignee_id])
    completed_by = relationship("User", foreign_keys=[completed_by_id])
    parent = relationship("Task", remote_side=[id], backref="subtasks")
    project = relationship("Project", back_populates="tasks")
    section = relationship("Section", back_populates="tasks")
    workspace = relationship("Workspace")


