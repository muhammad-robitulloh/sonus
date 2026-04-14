"""
Audio analysis routes.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from db.database import get_db
from db.models import Project, AudioFile
from schemas import AnalysisResultResponse
from services.analysis_service import AnalysisService
from services.project_service import ProjectService
from tasks.celery_app import analyze_audio_task
import os
import shutil

router = APIRouter(prefix="/api/analysis", tags=["analysis"])

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)


@router.post("/upload")
def upload_audio_file(
    project_id: int = Form(...),
    file: UploadFile = File(...),
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Upload an audio file to a project."""
    # Verify project ownership
    project = ProjectService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    if project.owner_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to upload files to this project",
        )
    
    # Save file
    file_path = os.path.join(UPLOAD_DIR, f"{project_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Create audio file record
    audio_file = AudioFile(
        project_id=project_id,
        filename=file.filename,
        file_path=file_path,
    )
    db.add(audio_file)
    db.commit()
    db.refresh(audio_file)
    
    return {
        "audio_file_id": audio_file.id,
        "filename": audio_file.filename,
        "message": "File uploaded successfully",
    }


@router.post("/analyze/{audio_file_id}")
def start_analysis(
    audio_file_id: int,
    analysis_type: str = "critique",
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Start an audio analysis task."""
    # Verify audio file ownership
    audio_file = db.query(AudioFile).filter(AudioFile.id == audio_file_id).first()
    if not audio_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Audio file not found",
        )
    
    project = ProjectService.get_project_by_id(db, audio_file.project_id)
    if project.owner_id != current_user["user_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to analyze this file",
        )
    
    # Queue analysis task
    task = analyze_audio_task.delay(audio_file_id, analysis_type)
    
    return {
        "task_id": task.id,
        "audio_file_id": audio_file_id,
        "analysis_type": analysis_type,
        "message": "Analysis task queued",
    }


@router.get("/results/{audio_file_id}", response_model=List[AnalysisResultResponse])
def get_audio_file_analyses(
    audio_file_id: int,
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Get all analysis results for an audio file."""
    # Verify audio file ownership
    audio_file = db.query(AudioFile).filter(AudioFile.id == audio_file_id).first()
    if not audio_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Audio file not found",
        )
    
    project = ProjectService.get_project_by_id(db, audio_file.project_id)
    if project.owner_id != current_user["user_id"] and not project.is_public:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view these results",
        )
    
    results = AnalysisService.get_audio_file_analyses(db, audio_file_id)
    return results


@router.get("/result/{result_id}", response_model=AnalysisResultResponse)
def get_analysis_result(
    result_id: int,
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Get a specific analysis result."""
    result = AnalysisService.get_analysis_result_by_id(db, result_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis result not found",
        )
    
    # Verify permission
    project = ProjectService.get_project_by_id(db, result.project_id)
    if project.owner_id != current_user["user_id"] and not project.is_public:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this result",
        )
    
    return result
