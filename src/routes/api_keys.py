"""
API key management routes.
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db.database import get_db
from schemas import APIKeyCreate, APIKeyResponse
from services.api_key_service import APIKeyService

router = APIRouter(prefix="/api/api-keys", tags=["api-keys"])


@router.post("/", response_model=APIKeyResponse)
def create_api_key(
    api_key_create: APIKeyCreate,
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Create a new API key."""
    api_key = APIKeyService.create_api_key(
        db,
        current_user["user_id"],
        api_key_create.name,
        api_key_create.expires_at,
    )
    return api_key


@router.get("/", response_model=List[APIKeyResponse])
def get_api_keys(
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Get all API keys for the current user."""
    api_keys = APIKeyService.get_user_api_keys(db, current_user["user_id"])
    return api_keys


@router.delete("/{api_key_id}")
def revoke_api_key(
    api_key_id: int,
    current_user: dict = Depends(lambda: {"user_id": 1}),  # Placeholder
    db: Session = Depends(get_db),
):
    """Revoke an API key."""
    try:
        APIKeyService.revoke_api_key(db, api_key_id, current_user["user_id"])
        return {"message": "API key revoked successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN if "permission" in str(e).lower() else status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
