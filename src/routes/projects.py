"""
Project management routes.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db.database import get_db
from schemas import ProjectCreate, ProjectUpdate, ProjectResponse
from services.project_service import ProjectService

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("/", response_model=ProjectResponse)
def create_project(
    project_create: ProjectCreate,
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Create a new project."""
    try:
        project = ProjectService.create_project(db, project_create, current_user["user_id"])
        return project
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/", response_model=List[ProjectResponse])
def get_user_projects(
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Get all projects for the current user."""
    projects = ProjectService.get_user_projects(db, current_user["user_id"])
    return projects


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: int,
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Get a specific project."""
    project = ProjectService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Check permissions
    if project.owner_id != current_user["user_id"] and not project.is_public:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this project",
        )
    
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    project_update: ProjectUpdate,
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Update a project."""
    try:
        project = ProjectService.update_project(db, project_id, project_update, current_user["user_id"])
        return project
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN if "permission" in str(e).lower() else status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.delete("/{project_id}")
def delete_project(
    project_id: int,
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Delete a project."""
    try:
        ProjectService.delete_project(db, project_id, current_user["user_id"])
        return {"message": "Project deleted successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN if "permission" in str(e).lower() else status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
