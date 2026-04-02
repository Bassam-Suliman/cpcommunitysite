"""
User service for handling user-related business logic.
"""
from sqlalchemy.orm import Session
from app.models import User, UserStats
from app.schemas import UserRegisterRequest
from app.utils.auth import hash_password


class UserService:
    """Service for user operations."""

    @staticmethod
    def create_user(db: Session, user_data: UserRegisterRequest) -> User:
        """
        Create a new user with their stats.
        
        Args:
            db: Database session
            user_data: User registration data
            
        Returns:
            Created user object
        """
        # Check if user already exists
        existing_user = db.query(User).filter(
            (User.username == user_data.username) |
            (User.email == user_data.email) |
            (User.codeforces_handle == user_data.codeforces_handle)
        ).first()
        
        if existing_user:
            raise ValueError("User with this username, email, or Codeforces handle already exists")
        
        # Hash password
        hashed_password = hash_password(user_data.password)
        
        # Create user
        user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=hashed_password,
            full_name=user_data.full_name,
            codeforces_handle=user_data.codeforces_handle,
            telegram_handle=user_data.telegram_handle,
            country=user_data.country,
        )
        
        db.add(user)
        db.flush()  # Flush to get the user ID
        
        # Create user stats
        user_stats = UserStats(user_id=user.id)
        db.add(user_stats)
        
        db.commit()
        db.refresh(user)
        
        return user

    @staticmethod
    def get_user_by_username(db: Session, username: str) -> User | None:
        """
        Get user by username.
        
        Args:
            db: Database session
            username: Username to search for
            
        Returns:
            User object or None
        """
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> User | None:
        """
        Get user by email.
        
        Args:
            db: Database session
            email: Email to search for
            
        Returns:
            User object or None
        """
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User | None:
        """
        Get user by ID.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            User object or None
        """
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_codeforces_handle(db: Session, handle: str) -> User | None:
        """
        Get user by Codeforces handle.
        
        Args:
            db: Database session
            handle: Codeforces handle
            
        Returns:
            User object or None
        """
        return db.query(User).filter(User.codeforces_handle == handle).first()

    @staticmethod
    def update_user(db: Session, user_id: int, update_data: dict) -> User | None:
        """
        Update user information.
        
        Args:
            db: Database session
            user_id: User ID to update
            update_data: Dictionary with fields to update
            
        Returns:
            Updated user object or None
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        for key, value in update_data.items():
            if value is not None and hasattr(user, key):
                setattr(user, key, value)
        
        db.commit()
        db.refresh(user)
        
        return user

    @staticmethod
    def get_active_users(db: Session, limit: int = 10, offset: int = 0) -> list[User]:
        """
        Get active users with pagination.
        
        Args:
            db: Database session
            limit: Number of users to return
            offset: Offset for pagination
            
        Returns:
            List of active users
        """
        return db.query(User).filter(User.is_active == True).limit(limit).offset(offset).all()
