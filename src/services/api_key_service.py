"""
API key management service.
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from db.models import APIKey, User
from auth.security import generate_api_key


class APIKeyService:
    """Service for API key management."""
    
    @staticmethod
    def create_api_key(
        db: Session,
        user_id: int,
        name: str,
        expires_at: Optional[datetime] = None
    ) -> APIKey:
        """Create a new API key for a user."""
        key = generate_api_key()
        
        db_api_key = APIKey(
            user_id=user_id,
            key=key,
            name=name,
            expires_at=expires_at,
        )
        db.add(db_api_key)
        db.commit()
        db.refresh(db_api_key)
        return db_api_key
    
    @staticmethod
    def get_api_key_by_key(db: Session, key: str) -> Optional[APIKey]:
        """Get API key by key string."""
        return db.query(APIKey).filter(APIKey.key == key).first()
    
    @staticmethod
    def get_user_api_keys(db: Session, user_id: int) -> List[APIKey]:
        """Get all API keys for a user."""
        return db.query(APIKey).filter(APIKey.user_id == user_id).all()
    
    @staticmethod
    def revoke_api_key(db: Session, api_key_id: int, user_id: int) -> bool:
        """Revoke an API key (only by owner)."""
        api_key = db.query(APIKey).filter(APIKey.id == api_key_id).first()
        
        if not api_key:
            raise ValueError("API key not found")
        
        if api_key.user_id != user_id:
            raise ValueError("You don't have permission to revoke this API key")
        
        api_key.is_active = False
        db.commit()
        return True
    
    @staticmethod
    def validate_api_key(db: Session, key: str) -> Optional[User]:
        """Validate an API key and return the associated user."""
        api_key = APIKeyService.get_api_key_by_key(db, key)
        
        if not api_key or not api_key.is_active:
            return None
        
        # Check expiration
        if api_key.expires_at and datetime.utcnow() > api_key.expires_at:
            return None
        
        # Update last used time
        api_key.last_used_at = datetime.utcnow()
        db.commit()
        
        return api_key.user
