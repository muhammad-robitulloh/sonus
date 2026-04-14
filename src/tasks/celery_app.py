"""
Celery configuration for background task processing.
"""
import os
from celery import Celery

# Create Celery app
celery_app = Celery(
    "sonus",
    broker=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0"),
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes hard limit
    task_soft_time_limit=25 * 60,  # 25 minutes soft limit
)


@celery_app.task(bind=True)
def analyze_audio_task(self, audio_file_id: int, analysis_type: str):
    """Background task for audio analysis."""
    from db.database import SessionLocal
    from db.models import AudioFile, AnalysisResult
    from core.brain import SonusBrain
    from services.analysis_service import AnalysisService
    import time
    
    db = SessionLocal()
    try:
        # Get audio file
        audio_file = db.query(AudioFile).filter(AudioFile.id == audio_file_id).first()
        if not audio_file:
            raise ValueError(f"Audio file {audio_file_id} not found")
        
        # Create analysis result with pending status
        analysis_result = AnalysisResult(
            project_id=audio_file.project_id,
            audio_file_id=audio_file_id,
            analysis_type=analysis_type,
            result_data={},
            status="processing",
        )
        db.add(analysis_result)
        db.commit()
        db.refresh(analysis_result)
        
        # Perform analysis
        brain = SonusBrain()
        brain.load_track(audio_file.file_path)
        
        start_time = time.time()
        
        if analysis_type == "critique":
            result = brain.critique_production()
        elif analysis_type == "vibe":
            result = brain.deep_vibe_analysis()
        elif analysis_type == "psycho":
            result = brain.analyze_psycho_masking()
        elif analysis_type == "harmonic":
            result = brain.analyze_harmonics_and_transients()
        else:
            raise ValueError(f"Unknown analysis type: {analysis_type}")
        
        processing_time = time.time() - start_time
        
        # Update result
        analysis_result.result_data = result
        analysis_result.status = "completed"
        analysis_result.processing_time = processing_time
        db.commit()
        
        return {
            "status": "completed",
            "analysis_id": analysis_result.id,
            "processing_time": processing_time,
        }
    
    except Exception as e:
        # Update result with error
        analysis_result.status = "failed"
        analysis_result.error_message = str(e)
        db.commit()
        
        raise
    
    finally:
        db.close()


@celery_app.task
def cleanup_old_analyses(days: int = 30):
    """Cleanup old analysis results."""
    from db.database import SessionLocal
    from db.models import AnalysisResult
    from datetime import datetime, timedelta
    
    db = SessionLocal()
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        db.query(AnalysisResult).filter(
            AnalysisResult.created_at < cutoff_date
        ).delete()
        db.commit()
    finally:
        db.close()
