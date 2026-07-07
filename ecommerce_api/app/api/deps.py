from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.core.security import decode_token
from app.crud.user import get_user_by_id
from app.db.database import get_db
from app.models.user import User, RoleEnum

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise UnauthorizedException("Invalid or expired access token")

    user_id = payload.get("sub")
    user = get_user_by_id(db, int(user_id), include_deleted=True)
    if not user:
        raise UnauthorizedException("User not found")
    if user.is_deleted:
        raise UnauthorizedException("This account has been deleted")
    if not user.is_active:
        raise UnauthorizedException("This account is inactive")
    return user


def get_current_active_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != RoleEnum.admin:
        raise ForbiddenException("Admin privileges are required for this action")
    return current_user
