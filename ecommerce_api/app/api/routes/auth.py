from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.exceptions import BadRequestException, UnauthorizedException, ConflictException
from app.core.security import create_access_token, verify_password, hash_password
from app.crud.user import (
    authenticate_user, create_user, get_user_by_email, store_refresh_token,
    get_valid_refresh_token, revoke_refresh_token,
)
from app.db.database import get_db
from app.models.user import User, RoleEnum
from app.schemas.auth import Token, LoginRequest, RefreshRequest, AccessTokenOnly
from app.schemas.common import MessageResponse
from app.schemas.user import UserCreate, UserOut, ChangePassword

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new (normal) user account."""
    if get_user_by_email(db, user_in.email):
        raise ConflictException("An account with this email already exists")
    user = create_user(db, user_in, role=RoleEnum.user)
    return user


@router.post("/login", response_model=Token)
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate with email + password and receive an access + refresh token pair."""
    user = authenticate_user(db, credentials.email, credentials.password)
    if not user:
        raise UnauthorizedException("Incorrect email or password")

    access_token = create_access_token(user.id, user.role.value)
    refresh_token = store_refresh_token(db, user.id)
    return Token(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh", response_model=AccessTokenOnly)
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)):
    """Exchange a valid refresh token for a brand-new access token."""
    from app.core.security import decode_token

    data = decode_token(payload.refresh_token)
    if not data or data.get("type") != "refresh":
        raise UnauthorizedException("Invalid or expired refresh token")

    db_token = get_valid_refresh_token(db, payload.refresh_token)
    if not db_token:
        raise UnauthorizedException("Refresh token has been revoked or does not exist")

    from app.crud.user import get_user_by_id
    user = get_user_by_id(db, int(data["sub"]))
    if not user or user.is_deleted or not user.is_active:
        raise UnauthorizedException("User is not eligible to refresh a session")

    new_access_token = create_access_token(user.id, user.role.value)
    return AccessTokenOnly(access_token=new_access_token)


@router.post("/logout", response_model=MessageResponse)
def logout(payload: RefreshRequest, db: Session = Depends(get_db)):
    """Revoke a refresh token (effectively logs the session out)."""
    revoke_refresh_token(db, payload.refresh_token)
    return MessageResponse(message="Logged out successfully")


@router.get("/me", response_model=UserOut)
def read_own_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/change-password", response_model=MessageResponse)
def change_password(payload: ChangePassword, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(payload.old_password, current_user.hashed_password):
        raise BadRequestException("Old password is incorrect")
    current_user.hashed_password = hash_password(payload.new_password)
    db.commit()
    return MessageResponse(message="Password updated successfully")
