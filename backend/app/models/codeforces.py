"""
Codeforces verification models.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class CodeForcesVerification(Base):
    """Model for storing Codeforces handle verification status."""
    __tablename__ = "codeforces_verifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False, index=True)
    codeforces_handle = Column(String(100), nullable=False)
    
    # Verification status
    is_verified = Column(Boolean, default=False, nullable=False)
    verification_token = Column(String(255), unique=True, nullable=False, index=True)
    
    # Verification attempt tracking
    required_problem_id = Column(String(10), default="4A", nullable=False)  # Problem ID: "4A"
    required_verdict = Column(String(20), default="COMPILATION_ERROR", nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    verified_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=False)  # Token expires after some time

    def __repr__(self):
        return f"<CodeForcesVerification(user_id={self.user_id}, handle={self.codeforces_handle}, verified={self.is_verified})>"
