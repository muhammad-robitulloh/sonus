"""
Project management service.
"""
from typing import List
from sqlalchemy.orm import Session
from db.models import Project, User
from schemas import ProjectCreate, ProjectUpdate, ProjectResponse


class ProjectService:
    """Service for project-related operations."""
    
    @staticmethod
    def create_project(db: Session, project_create: ProjectCreate, owner_id: int) -> Project:
        """Create a new project."""
        db_project = Project(
            name=project_create.name,
            description=project_create.description,
            owner_id=owner_id,
            is_public=project_create.is_public,
        )
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        return db_project
    
    @staticmethod
    def get_project_by_id(db: Session, project_id: int) -> Project:
        """Get project by ID."""
        return db.query(Project).filter(Project.id == project_id).first()
    
    @staticmethod
    def get_user_projects(db: Session, user_id: int) -> List[Project]:
        """Get all projects owned by a user."""
        return db.query(Project).filter(Project.owner_id == user_id).all()
    
    @staticmethod
    def update_project(db: Session, project_id: int, project_update: ProjectUpdate, user_id: int) -> Project:
        """Update a project (only by owner)."""
        project = db.query(Project).filter(Project.id == project_id).first()
        
        if not project:
            raise ValueError("Project not found")
        
        if project.owner_id != user_id:
            raise ValueError("You don't have permission to update this project")
        
        if project_update.name:
            project.name = project_update.name
        if project_update.description is not None:
            project.description = project_update.description
        if project_update.is_public is not None:
            project.is_public = project_update.is_public
        
        db.commit()
        db.refresh(project)
        return project
    
    @staticmethod
    def delete_project(db: Session, project_id: int, user_id: int) -> bool:
        """Delete a project (only by owner)."""
        project = db.query(Project).filter(Project.id == project_id).first()
        
        if not project:
            raise ValueError("Project not found")
        
        if project.owner_id != user_id:
            raise ValueError("You don't have permission to delete this project")
        
        db.delete(project)
        db.commit()
        return True
