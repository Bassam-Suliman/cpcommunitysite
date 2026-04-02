"""
Problem and user problem progress models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class Problem(Base):
    """Problem model for storing problem information."""
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    codeforces_id = Column(String(20), unique=True, nullable=False, index=True)  # e.g., "4A", "1B"
    title = Column(String(255), nullable=True)
    difficulty = Column(Integer, nullable=True)  # Rating on Codeforces
    category = Column(String(100), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # (Previously had relationship to UserProblemProgress; removed to reduce table size)

    def __repr__(self):
        return f"<Problem(id={self.id}, codeforces_id={self.codeforces_id}, title={self.title})>"


# Note: UserProblemProgress model removed per size concerns. We rely on Codeforces API
# for submissions and keep only aggregated leaderboard scores on the `users` table.
