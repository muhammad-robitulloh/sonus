"""
Pydantic schemas for request/response validation.
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    """Schema for user registration."""
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    """Schema for user login."""
    username: str
    password: str


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    username: str
    email: str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Schema for token response."""
    access_token: str
    token_type: str = "bearer"


class ProjectCreate(BaseModel):
    """Schema for project creation."""
    name: str
    description: Optional[str] = None
    is_public: bool = False


class ProjectUpdate(BaseModel):
    """Schema for project update."""
    name: Optional[str] = None
    description: Optional[str] = None
    is_public: Optional[bool] = None


class ProjectResponse(BaseModel):
    """Schema for project response."""
    id: int
    name: str
    description: Optional[str]
    owner_id: int
    is_public: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AudioFileResponse(BaseModel):
    """Schema for audio file response."""
    id: int
    project_id: int
    filename: str
    file_size: Optional[int]
    duration: Optional[float]
    sample_rate: Optional[int]
    channels: Optional[int]
    uploaded_at: datetime
    
    class Config:
        from_attributes = True


class AnalysisResultResponse(BaseModel):
    """Schema for analysis result response."""
    id: int
    project_id: int
    audio_file_id: int
    analysis_type: str
    status: str
    result_data: dict
    processing_time: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


class APIKeyCreate(BaseModel):
    """Schema for API key creation."""
    name: str
    expires_at: Optional[datetime] = None


class APIKeyResponse(BaseModel):
    """Schema for API key response."""
    id: int
    name: str
    key: str
    is_active: bool
    created_at: datetime
    expires_at: Optional[datetime]
    last_used_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class NotificationResponse(BaseModel):
    """Schema for notification response."""
    id: int
    title: str
    message: str
    notification_type: str
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
