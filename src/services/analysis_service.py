"""
Analysis management service.
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from db.models import AnalysisResult, AudioFile, Project


class AnalysisService:
    """Service for analysis-related operations."""
    
    @staticmethod
    def create_analysis_result(
        db: Session,
        project_id: int,
        audio_file_id: int,
        analysis_type: str,
        result_data: dict,
        processing_time: Optional[float] = None,
    ) -> AnalysisResult:
        """Create a new analysis result."""
        db_result = AnalysisResult(
            project_id=project_id,
            audio_file_id=audio_file_id,
            analysis_type=analysis_type,
            result_data=result_data,
            status="completed",
            processing_time=processing_time,
        )
        db.add(db_result)
        db.commit()
        db.refresh(db_result)
        return db_result
    
    @staticmethod
    def get_analysis_result_by_id(db: Session, result_id: int) -> Optional[AnalysisResult]:
        """Get analysis result by ID."""
        return db.query(AnalysisResult).filter(AnalysisResult.id == result_id).first()
    
    @staticmethod
    def get_audio_file_analyses(db: Session, audio_file_id: int) -> List[AnalysisResult]:
        """Get all analyses for an audio file."""
        return db.query(AnalysisResult).filter(
            AnalysisResult.audio_file_id == audio_file_id
        ).all()
    
    @staticmethod
    def get_project_analyses(db: Session, project_id: int) -> List[AnalysisResult]:
        """Get all analyses for a project."""
        return db.query(AnalysisResult).filter(
            AnalysisResult.project_id == project_id
        ).all()
    
    @staticmethod
    def update_analysis_status(
        db: Session,
        result_id: int,
        status: str,
        error_message: Optional[str] = None,
    ) -> AnalysisResult:
        """Update analysis result status."""
        result = db.query(AnalysisResult).filter(AnalysisResult.id == result_id).first()
        
        if not result:
            raise ValueError("Analysis result not found")
        
        result.status = status
        if error_message:
            result.error_message = error_message
        
        db.commit()
        db.refresh(result)
        return result
    
    @staticmethod
    def delete_analysis_result(db: Session, result_id: int) -> bool:
        """Delete an analysis result."""
        result = db.query(AnalysisResult).filter(AnalysisResult.id == result_id).first()
        
        if not result:
            raise ValueError("Analysis result not found")
        
        db.delete(result)
        db.commit()
        return True
