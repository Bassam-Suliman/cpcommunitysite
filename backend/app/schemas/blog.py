"""
Pydantic schemas for blog posts, comments, and likes.
"""
from datetime import datetime
from pydantic import BaseModel, Field


class BlogCommentResponse(BaseModel):
    """Schema for blog comment response."""
    id: int
    post_id: int
    author_id: int
    content: str
    likes_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BlogCommentCreateRequest(BaseModel):
    """Schema for creating a blog comment."""
    content: str = Field(..., min_length=1, max_length=2000, description="Comment content")


class BlogLikeResponse(BaseModel):
    """Schema for blog like response."""
    id: int
    post_id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class BlogPostResponse(BaseModel):
    """Schema for blog post response."""
    id: int
    author_id: int
    title: str
    content: str
    slug: str
    is_published: bool
    views_count: int
    created_at: datetime
    updated_at: datetime
    published_at: datetime | None
    comments: list[BlogCommentResponse] = []

    class Config:
        from_attributes = True


class BlogPostCreateRequest(BaseModel):
    """Schema for creating a blog post."""
    title: str = Field(..., min_length=5, max_length=255, description="Post title")
    content: str = Field(..., min_length=10, description="Post content")
    is_published: bool = Field(default=False, description="Publish post immediately")


class BlogPostUpdateRequest(BaseModel):
    """Schema for updating a blog post."""
    title: str | None = Field(None, min_length=5, max_length=255)
    content: str | None = Field(None, min_length=10)
    is_published: bool | None = None
