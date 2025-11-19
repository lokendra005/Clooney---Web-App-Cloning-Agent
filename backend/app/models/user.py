"""
User model
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from app.core.database import Base


class User(Base):
    """User model representing Asana users"""
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    gid = Column(String, unique=True, nullable=False, index=True)  # Asana GID
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    photo = Column(Text, nullable=True)
    is_workspace_admin = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


