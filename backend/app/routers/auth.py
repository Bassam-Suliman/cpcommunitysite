"""
Authentication routes for user registration, login, and token refresh.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from typing import Optional
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse,
    TokenRefreshRequest,
    UserUpdateRequest,
)
from app.services.user import UserService
from app.utils.auth import (
    create_access_token,
    create_refresh_token,
    verify_password,
    verify_token,
    extract_user_id_from_token,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=dict)
def register(user_data: UserRegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new user.
    
    Args:
        user_data: User registration data
        db: Database session
        
    Returns:
        Access token, refresh token, and user data
    """
    try:
        user = UserService.create_user(db, user_data)
        access_token = create_access_token({"sub": str(user.id)})
        refresh_token = create_refresh_token({"sub": str(user.id)})
        return {
            "message": "User registered successfully",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user_id": user.id,
            "username": user.username,
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed",
        )


@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLoginRequest, db: Session = Depends(get_db)):
    """
    Login user and return access and refresh tokens.
    
    Args:
        credentials: Login credentials
        db: Database session
        
    Returns:
        Access token, refresh token, and token type
    """
    # Try to find user by username or email
    user = UserService.get_user_by_username(db, credentials.username)
    if not user:
        user = UserService.get_user_by_email(db, credentials.username)
    
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username/email or password",
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )
    
    # Create tokens
    access_token = create_access_token(data={"sub": str(user.id), "username": user.username})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=30 * 60,  # 30 minutes in seconds
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(request: TokenRefreshRequest, db: Session = Depends(get_db)):
    """
    Refresh access token using a valid refresh token.
    
    Args:
        request: Refresh token request
        db: Database session
        
    Returns:
        New access token and refresh token
    """
    payload = verify_token(request.refresh_token)
    
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )
    
    user_id = payload.get("sub")
    # Convert string user_id back to int
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token format",
        )
    
    user = UserService.get_user_by_id(db, user_id)
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    
    # Create new tokens
    access_token = create_access_token(data={"sub": str(user.id), "username": user.username})
    new_refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        expires_in=30 * 60,  # 30 minutes in seconds
    )


@router.get("/me", response_model=UserResponse)
def get_current_user(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """
    Get current authenticated user information.
    
    Args:
        authorization: Authorization header with Bearer token
        db: Database session
        
    Returns:
        Current user information
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    
    # Extract token from Authorization header
    token = authorization
    if token.startswith("Bearer "):
        token = token[7:]
    
    user_id = extract_user_id_from_token(token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    
    user = UserService.get_user_by_id(db, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    return user


@router.put("/me", response_model=UserResponse)
def update_current_user(
    request: UserUpdateRequest,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    """
    Update current authenticated user profile.
    
    Requires:
    - Authorization header with Bearer token
    - Current password verification (required for any update)
    
    Args:
        request: User update data (must include current_password)
        authorization: Authorization header with Bearer token
        db: Database session
        
    Returns:
        Updated user information
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    
    # Extract token from Authorization header
    token = authorization
    if token.startswith("Bearer "):
        token = token[7:]
    
    user_id = extract_user_id_from_token(token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    
    user = UserService.get_user_by_id(db, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    # Verify current password is provided and correct
    if not request.current_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is required to make changes",
        )
    
    if not verify_password(request.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password",
        )
    
    # Update email if provided
    if request.email and request.email != user.email:
        # Check if email already exists
        existing = UserService.get_user_by_email(db, request.email)
        if existing and existing.id != user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already in use",
            )
        user.email = request.email
    
    # Update password if provided
    if request.password:
        from app.utils.auth import hash_password
        user.password_hash = hash_password(request.password)
    
    # Update codeforces handle if provided
    if request.codeforces_handle and request.codeforces_handle != user.codeforces_handle:
        # Check if handle already exists (either current or pending)
        existing = UserService.get_user_by_codeforces_handle(db, request.codeforces_handle)
        if existing and existing.id != user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Codeforces handle already registered",
            )
        # Store in pending - don't update actual handle yet
        user.pending_codeforces_handle = request.codeforces_handle
        user.codeforces_handle_verified = False
    
    # Update other optional fields
    if request.full_name is not None:
        user.full_name = request.full_name
    if request.bio is not None:
        user.bio = request.bio
    if request.country is not None:
        user.country = request.country
    if request.telegram_handle is not None:
        user.telegram_handle = request.telegram_handle
    if request.profile_image_url is not None:
        user.profile_image_url = request.profile_image_url
    
    db.commit()
    return user


@router.delete("/me", response_model=dict)
def delete_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    """
    Delete current authenticated user account.
    
    Args:
        authorization: Authorization header with Bearer token
        db: Database session
        
    Returns:
        Deletion confirmation message
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    
    # Extract token from Authorization header
    token = authorization
    if token.startswith("Bearer "):
        token = token[7:]
    
    user_id = extract_user_id_from_token(token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    
    user = UserService.get_user_by_id(db, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    username = user.username
    db.delete(user)
    db.commit()
    
    return {
        "message": f"User {username} has been deleted successfully",
        "deleted_user_id": user_id,
    }
