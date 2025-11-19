"""
Project endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from app.core.database import get_db
from app.models.project import Project
from app.models.workspace import Workspace
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse

router = APIRouter()


@router.get("/", response_model=List[ProjectResponse])
async def get_projects(
    workspace: Optional[UUID] = Query(None, description="Filter by workspace ID"),
    archived: Optional[bool] = Query(None, description="Filter by archived status"),
    limit: int = Query(100, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get list of projects"""
    query = db.query(Project)
    
    if workspace:
        query = query.filter(Project.workspace_id == workspace)
    
    if archived is not None:
        query = query.filter(Project.archived == archived)
    else:
        query = query.filter(Project.archived == False)
    
    projects = query.offset(offset).limit(limit).all()
    return projects


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: UUID, db: Session = Depends(get_db)):
    """Get project by ID"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.post("/", response_model=ProjectResponse, status_code=201)
async def create_project(project_data: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project"""
    # Verify workspace exists
    workspace = db.query(Workspace).filter(Workspace.id == project_data.workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    
    import uuid
    gid = project_data.gid or str(uuid.uuid4())
    
    project = Project(
        gid=gid,
        name=project_data.name,
        notes=project_data.notes,
        color=project_data.color,
        default_view=project_data.default_view,
        archived=project_data.archived,
        public=project_data.public,
        due_date=project_data.due_date,
        start_on=project_data.start_on,
        current_status=project_data.current_status,
        workspace_id=project_data.workspace_id,
        owner_id=project_data.owner_id
    )
    
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db)
):
    """Update a project"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    update_data = project_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)
    
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=204)
async def delete_project(project_id: UUID, db: Session = Depends(get_db)):
    """Delete a project (soft delete by archiving)"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project.archived = True
    db.commit()
    return None


