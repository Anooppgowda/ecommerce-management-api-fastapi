from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password, verify_password, create_refresh_token
from app.models.user import User, RefreshToken, RoleEnum
from app.schemas.user import UserCreate


def get_user_by_email(db: Session, email: str, include_deleted: bool = True) -> Optional[User]:
    q = db.query(User).filter(User.email == email)
    if not include_deleted:
        q = q.filter(User.is_deleted == False)  # noqa: E712
    return q.first()


def get_user_by_id(db: Session, user_id: int, include_deleted: bool = True) -> Optional[User]:
    q = db.query(User).filter(User.id == user_id)
    if not include_deleted:
        q = q.filter(User.is_deleted == False)  # noqa: E712
    return q.first()


def create_user(db: Session, user_in: UserCreate, role: RoleEnum = RoleEnum.user) -> User:
    user = User(
        full_name=user_in.full_name,
        email=user_in.email,
        hashed_password=hash_password(user_in.password),
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    user = get_user_by_email(db, email, include_deleted=False)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


def store_refresh_token(db: Session, user_id: int) -> str:
    token = create_refresh_token(user_id)
    expires_at = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    db_token = RefreshToken(token=token, user_id=user_id, expires_at=expires_at)
    db.add(db_token)
    db.commit()
    return token


def get_valid_refresh_token(db: Session, token: str) -> Optional[RefreshToken]:
    return (
        db.query(RefreshToken)
        .filter(RefreshToken.token == token, RefreshToken.revoked == False)  # noqa: E712
        .first()
    )


def revoke_refresh_token(db: Session, token: str) -> None:
    db_token = db.query(RefreshToken).filter(RefreshToken.token == token).first()
    if db_token:
        db_token.revoked = True
        db.commit()


def list_users(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: Optional[str] = None,
    role: Optional[RoleEnum] = None,
    is_active: Optional[bool] = None,
    include_deleted: bool = False,
    sort_by: str = "created_at",
    sort_order: str = "desc",
):
    query = db.query(User)

    if not include_deleted:
        query = query.filter(User.is_deleted == False)  # noqa: E712

    if search:
        like = f"%{search}%"
        query = query.filter(or_(User.full_name.ilike(like), User.email.ilike(like)))

    if role:
        query = query.filter(User.role == role)

    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    sort_column = getattr(User, sort_by, User.created_at)
    query = query.order_by(sort_column.asc() if sort_order == "asc" else sort_column.desc())

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def soft_delete_user(db: Session, user: User) -> User:
    user.is_deleted = True
    user.is_active = False
    db.commit()
    db.refresh(user)
    return user


def restore_user(db: Session, user: User) -> User:
    user.is_deleted = False
    user.is_active = True
    db.commit()
    db.refresh(user)
    return user
