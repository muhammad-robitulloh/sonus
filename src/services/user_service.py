"""
User management service.
"""
from sqlalchemy.orm import Session
from db.models import User
from auth.security import hash_password, verify_password, create_access_token
from schemas import UserCreate, UserLogin, TokenResponse


class UserService:
    """Service for user-related operations."""
    
    @staticmethod
    def create_user(db: Session, user_create: UserCreate) -> User:
        """Create a new user."""
        # Check if user already exists
        existing_user = db.query(User).filter(
            (User.username == user_create.username) | (User.email == user_create.email)
        ).first()
        
        if existing_user:
            raise ValueError("Username or email already exists")
        
        # Create new user
        hashed_password = hash_password(user_create.password)
        db_user = User(
            username=user_create.username,
            email=user_create.email,
            full_name=user_create.full_name,
            hashed_password=hashed_password,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    
    @staticmethod
    def authenticate_user(db: Session, user_login: UserLogin) -> TokenResponse:
        """Authenticate a user and return access token."""
        user = db.query(User).filter(User.username == user_login.username).first()
        
        if not user or not verify_password(user_login.password, user.hashed_password):
            raise ValueError("Invalid username or password")
        
        if not user.is_active:
            raise ValueError("User account is inactive")
        
        # Create access token
        access_token = create_access_token(
            data={"sub": user.username, "user_id": user.id}
        )
        
        return TokenResponse(access_token=access_token)
    
    @staticmethod
    def get_user_by_username(db: Session, username: str) -> User:
        """Get user by username."""
        return db.query(User).filter(User.username == username).first()
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User:
        """Get user by ID."""
        return db.query(User).filter(User.id == user_id).first()
