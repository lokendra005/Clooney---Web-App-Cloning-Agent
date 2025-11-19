"""
Workspace endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from app.core.database import get_db
from app.models.workspace import Workspace
from app.schemas.workspace import WorkspaceCreate, WorkspaceUpdate, WorkspaceResponse

router = APIRouter()


@router.get("/", response_model=List[WorkspaceResponse])
async def get_workspaces(
    limit: int = Query(100, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get list of workspaces"""
    workspaces = db.query(Workspace).filter(
        Workspace.is_active == True
    ).offset(offset).limit(limit).all()
    return workspaces


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(workspace_id: UUID, db: Session = Depends(get_db)):
    """Get workspace by ID"""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace


@router.post("/", response_model=WorkspaceResponse, status_code=201)
async def create_workspace(workspace_data: WorkspaceCreate, db: Session = Depends(get_db)):
    """Create a new workspace"""
    import uuid
    gid = workspace_data.gid or str(uuid.uuid4())
    
    workspace = Workspace(
        gid=gid,
        name=workspace_data.name,
        description=workspace_data.description,
        is_organization=workspace_data.is_organization
    )
    
    db.add(workspace)
    db.commit()
    db.refresh(workspace)
    return workspace


@router.put("/{workspace_id}", response_model=WorkspaceResponse)
async def update_workspace(
    workspace_id: UUID,
    workspace_data: WorkspaceUpdate,
    db: Session = Depends(get_db)
):
    """Update a workspace"""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    
    update_data = workspace_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(workspace, field, value)
    
    db.commit()
    db.refresh(workspace)
    return workspace


@router.delete("/{workspace_id}", status_code=204)
async def delete_workspace(workspace_id: UUID, db: Session = Depends(get_db)):
    """Delete a workspace (soft delete)"""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    
    workspace.is_active = False
    db.commit()
    return None


