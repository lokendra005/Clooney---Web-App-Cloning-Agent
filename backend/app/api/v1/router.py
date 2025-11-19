"""
Main API router
"""
from fastapi import APIRouter
from app.api.v1.endpoints import users, projects, tasks, workspaces, sections, home

api_router = APIRouter()

api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(workspaces.router, prefix="/workspaces", tags=["workspaces"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
api_router.include_router(sections.router, prefix="/sections", tags=["sections"])
api_router.include_router(home.router, prefix="/home", tags=["home"])


