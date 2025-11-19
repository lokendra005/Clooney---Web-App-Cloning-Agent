"""
Section endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from app.core.database import get_db
from app.models.section import Section
from app.models.project import Project
from app.schemas.section import SectionCreate, SectionUpdate, SectionResponse

router = APIRouter()


@router.get("/", response_model=List[SectionResponse])
async def get_sections(
    project: Optional[UUID] = Query(None, description="Filter by project ID"),
    limit: int = Query(100, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get list of sections"""
    query = db.query(Section)
    
    if project:
        query = query.filter(Section.project_id == project)
    
    sections = query.order_by(Section.position).offset(offset).limit(limit).all()
    return sections


@router.get("/{section_id}", response_model=SectionResponse)
async def get_section(section_id: UUID, db: Session = Depends(get_db)):
    """Get section by ID"""
    section = db.query(Section).filter(Section.id == section_id).first()
    if not section:
        raise HTTPException(status_code=404, detail="Section not found")
    return section


@router.post("/", response_model=SectionResponse, status_code=201)
async def create_section(section_data: SectionCreate, db: Session = Depends(get_db)):
    """Create a new section"""
    # Verify project exists
    project = db.query(Project).filter(Project.id == section_data.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    import uuid
    gid = section_data.gid or str(uuid.uuid4())
    
    section = Section(
        gid=gid,
        name=section_data.name,
        project_id=section_data.project_id,
        position=section_data.position
    )
    
    db.add(section)
    db.commit()
    db.refresh(section)
    return section


@router.put("/{section_id}", response_model=SectionResponse)
async def update_section(
    section_id: UUID,
    section_data: SectionUpdate,
    db: Session = Depends(get_db)
):
    """Update a section"""
    section = db.query(Section).filter(Section.id == section_id).first()
    if not section:
        raise HTTPException(status_code=404, detail="Section not found")
    
    update_data = section_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(section, field, value)
    
    db.commit()
    db.refresh(section)
    return section


@router.delete("/{section_id}", status_code=204)
async def delete_section(section_id: UUID, db: Session = Depends(get_db)):
    """Delete a section"""
    section = db.query(Section).filter(Section.id == section_id).first()
    if not section:
        raise HTTPException(status_code=404, detail="Section not found")
    
    db.delete(section)
    db.commit()
    return None


