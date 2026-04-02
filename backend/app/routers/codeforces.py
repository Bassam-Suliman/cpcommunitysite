"""
Codeforces verification routes for handle verification.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from typing import Optional
import logging
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    CodeForcesVerificationStartRequest,
    CodeForcesVerificationRequest,
    CodeForcesVerificationResponse,
    CodeForcesVerificationCheckResponse,
)
from app.services.user import UserService
from app.services.codeforces import CodeForcesVerificationService
from app.utils.auth import extract_user_id_from_token, verify_token

# Logger for debugging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/codeforces", tags=["Codeforces Verification"])


@router.post("/verify/start", response_model=CodeForcesVerificationResponse)
def start_verification(
    request: CodeForcesVerificationStartRequest,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
):
    """
    Start Codeforces handle verification process.
    
    User must be authenticated. A verification token is generated.
    User needs to submit a COMPILATION_ERROR on problem 4A (Watermelon).
    
    Args:
        request: Verification start request with Codeforces handle
        authorization: Authorization header with Bearer token
        db: Database session
        
    Returns:
        Verification token and instructions
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    # Extract token from Authorization header
    token = authorization
    logger.debug("Authorization header received: %s", authorization)
    if token and token.startswith("Bearer "):
        token = token[7:]

    # Log decoded payload (for debugging)
    try:
        payload = verify_token(token) if token else None
        logger.debug("Decoded token payload: %s", payload)
    except Exception as e:
        logger.exception("Error decoding token: %s", e)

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

    # Use pending handle if available (from profile edit), otherwise use provided handle
    handle_to_verify = user.pending_codeforces_handle or request.codeforces_handle

    # Check if handle is already in use
    existing_user = UserService.get_user_by_codeforces_handle(
        db, handle_to_verify
    )
    if existing_user and existing_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This Codeforces handle is already registered",
        )

    # Create verification token
    verification = CodeForcesVerificationService.create_verification_token(
        db=db,
        user_id=user_id,
        codeforces_handle=handle_to_verify,
        expires_in_minutes=10,
    )

    return CodeForcesVerificationResponse(
        verification_token=verification.verification_token,
        problem_id=verification.required_problem_id,
        required_verdict=verification.required_verdict,
        instructions=(
            f"To verify your Codeforces handle, please:\n"
            f"1. Go to https://codeforces.com/problemset/problem/{verification.required_problem_id}\n"
            f"2. Submit any code that produces a COMPILATION_ERROR\n"
            f"3. Your submission will be verified automatically\n"
            f"Token expires in 10 minutes."
        ),
        expires_at=verification.expires_at,
        is_verified=verification.is_verified,
    )


@router.post("/verify/check", response_model=CodeForcesVerificationCheckResponse)
async def check_verification(
    request: CodeForcesVerificationRequest,
    db: Session = Depends(get_db),
):
    """
    Check if Codeforces handle verification is complete.
    
    Fetches the last 10 submissions from Codeforces API and verifies
    if the user submitted a COMPILATION_ERROR on problem 4A.
    
    Args:
        request: Verification check request with token
        db: Database session
        
    Returns:
        Verification status and message
    """
    is_verified, message = await CodeForcesVerificationService.verify_submission(
        db=db,
        token=request.verification_token,
        time_window_seconds=300,  # 5 minutes to account for Codeforces API delay
    )

    if is_verified:
        # Update user's Codeforces handle
        verification = CodeForcesVerificationService.get_verification_by_token(
            db, request.verification_token
        )

        if verification:
            user = UserService.get_user_by_id(db, verification.user_id)
            if user:
                # If user has a pending handle, confirm it; otherwise set it as current
                if user.pending_codeforces_handle:
                    user.codeforces_handle = user.pending_codeforces_handle
                    user.pending_codeforces_handle = None
                else:
                    user.codeforces_handle = verification.codeforces_handle
                user.codeforces_handle_verified = True
                db.commit()

    return CodeForcesVerificationCheckResponse(
        is_verified=is_verified,
        message=message,
    )


@router.get("/verify/status/{user_id}")
def get_verification_status(
    user_id: int,
    db: Session = Depends(get_db),
):
    """
    Get the verification status of a user.
    
    Args:
        user_id: User ID
        db: Database session
        
    Returns:
        Verification status
    """
    verification = CodeForcesVerificationService.get_verification_by_user_id(
        db, user_id
    )

    if not verification:
        return {
            "user_id": user_id,
            "is_verified": False,
            "message": "No verification record found",
        }

    return {
        "user_id": user_id,
        "codeforces_handle": verification.codeforces_handle,
        "is_verified": verification.is_verified,
        "verified_at": verification.verified_at,
        "created_at": verification.created_at,
    }
