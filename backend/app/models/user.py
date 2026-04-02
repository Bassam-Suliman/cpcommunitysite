"""
User and UserStats database models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    """User model for storing user information."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # Competitive programming handles
    codeforces_handle = Column(String(100), unique=True, nullable=False, index=True)
    codeforces_handle_verified = Column(Boolean, default=False, nullable=False)
    pending_codeforces_handle = Column(String(100), nullable=True, index=True)
    telegram_handle = Column(String(100), unique=True, nullable=True, index=True)
    
    # User profile
    full_name = Column(String(100), nullable=True)
    bio = Column(String(500), nullable=True)
    country = Column(String(50), nullable=True)
    profile_image_url = Column(String(255), nullable=True)
    
    # Account status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Leaderboard scores
    score = Column(Float, default=0.0, nullable=False)
    month_score = Column(Float, default=0.0, nullable=False)
    week_score = Column(Float, default=0.0, nullable=False)
    last_leaderboard_update = Column(DateTime, nullable=True)
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user_stats = relationship("UserStats", back_populates="user", uselist=False, cascade="all, delete-orphan")
    blog_posts = relationship("BlogPost", back_populates="author")
    blog_comments = relationship("BlogComment", back_populates="author")
    blog_likes = relationship("BlogLike", back_populates="user")
    

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, codeforces_handle={self.codeforces_handle})>"


class UserStats(Base):
    """User statistics and rating model."""
    __tablename__ = "user_stats"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True)
    
    # Statistics
    total_problems_solved = Column(Integer, default=0, nullable=False)
    total_contests_participated = Column(Integer, default=0, nullable=False)
    current_rating = Column(Float, default=1200.0, nullable=False)
    best_rating = Column(Float, default=1200.0, nullable=False)
    best_rank = Column(Integer, nullable=True)
    
    # Activity
    last_activity = Column(DateTime, default=datetime.utcnow, nullable=False)
    total_submission_time = Column(Integer, default=0)  # in minutes
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="user_stats")

    def __repr__(self):
        return f"<UserStats(user_id={self.user_id}, rating={self.current_rating}, problems_solved={self.total_problems_solved})>"
