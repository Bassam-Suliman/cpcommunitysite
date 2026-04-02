"""
Blog models for posts, comments, and likes.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class BlogPost(Base):
    """Blog post model."""
    __tablename__ = "blog_posts"

    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    slug = Column(String(255), unique=True, nullable=False, index=True)
    
    # Status
    is_published = Column(Boolean, default=False, nullable=False)
    views_count = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    published_at = Column(DateTime, nullable=True)
    
    # Relationships
    author = relationship("User", back_populates="blog_posts")
    comments = relationship("BlogComment", back_populates="post", cascade="all, delete-orphan")
    likes = relationship("BlogLike", back_populates="post", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<BlogPost(id={self.id}, title={self.title}, author_id={self.author_id})>"


class BlogComment(Base):
    """Blog comment model."""
    __tablename__ = "blog_comments"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("blog_posts.id"), nullable=False, index=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    content = Column(Text, nullable=False)
    likes_count = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    post = relationship("BlogPost", back_populates="comments")
    author = relationship("User", back_populates="blog_comments")

    def __repr__(self):
        return f"<BlogComment(id={self.id}, post_id={self.post_id}, author_id={self.author_id})>"


class BlogLike(Base):
    """Blog post like model."""
    __tablename__ = "blog_likes"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("blog_posts.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    post = relationship("BlogPost", back_populates="likes")
    user = relationship("User", back_populates="blog_likes")

    def __repr__(self):
        return f"<BlogLike(id={self.id}, post_id={self.post_id}, user_id={self.user_id})>"
