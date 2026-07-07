from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_admin, get_current_user
from app.core.exceptions import NotFoundException, BadRequestException
from app.crud.user import (
    list_users, get_user_by_id, soft_delete_user, restore_user, create_user,
)
from app.db.database import get_db
from app.models.user import User, RoleEnum
from app.schemas.common import PaginatedResponse, MessageResponse
from app.schemas.user import UserOut, UserUpdate, AdminUserUpdate, UserCreate
from app.utils.pagination import PaginationParams, build_paginated_response

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=PaginatedResponse[UserOut])
def get_users(
    pagination: PaginationParams = Depends(),
    search: Optional[str] = Query(None, description="Search by name or email"),
    role: Optional[RoleEnum] = Query(None),
    is_active: Optional[bool] = Query(None),
    include_deleted: bool = Query(False),
    sort_by: str = Query("created_at", description="id | full_name | email | created_at"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_active_admin),
):
    """List users - admin only. Supports pagination, search, filtering and sorting."""
    items, total = list_users(
        db, pagination.page, pagination.page_size, search, role, is_active,
        include_deleted, sort_by, sort_order,
    )
    return build_paginated_response(items, total, pagination.page, pagination.page_size)


@router.post("", response_model=UserOut, status_code=201)
def admin_create_user(user_in: UserCreate, role: RoleEnum = Query(RoleEnum.user),
                       db: Session = Depends(get_db), _: User = Depends(get_current_active_admin)):
    """Admin creates a user directly, optionally as another admin."""
    from app.crud.user import get_user_by_email
    from app.core.exceptions import ConflictException
    if get_user_by_email(db, user_in.email):
        raise ConflictException("An account with this email already exists")
    return create_user(db, user_in, role=role)


@router.get("/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Users can view their own profile; admins can view anyone."""
    if current_user.role != RoleEnum.admin and current_user.id != user_id:
        from app.core.exceptions import ForbiddenException
        raise ForbiddenException("You can only view your own profile")

    user = get_user_by_id(db, user_id, include_deleted=True)
    if not user:
        raise NotFoundException("User not found")
    return user


@router.put("/{user_id}", response_model=UserOut)
def update_user(user_id: int, payload: UserUpdate, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    """Users may update their own basic info; admins may update anyone."""
    if current_user.role != RoleEnum.admin and current_user.id != user_id:
        from app.core.exceptions import ForbiddenException
        raise ForbiddenException("You can only update your own profile")

    user = get_user_by_id(db, user_id)
    if not user:
        raise NotFoundException("User not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


@router.put("/{user_id}/role", response_model=UserOut)
def update_user_role(user_id: int, payload: AdminUserUpdate, db: Session = Depends(get_db),
                      _: User = Depends(get_current_active_admin)):
    """Admin-only: change a user's role and/or active state."""
    user = get_user_by_id(db, user_id)
    if not user:
        raise NotFoundException("User not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}", response_model=MessageResponse)
def delete_user(user_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_active_admin)):
    """Soft delete a user (admin only). Data is kept, but user is flagged as deleted."""
    user = get_user_by_id(db, user_id)
    if not user:
        raise NotFoundException("User not found")
    if user.is_deleted:
        raise BadRequestException("User is already deleted")
    soft_delete_user(db, user)
    return MessageResponse(message="User soft-deleted successfully")


@router.post("/{user_id}/restore", response_model=UserOut)
def restore_deleted_user(user_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_active_admin)):
    """Restore a previously soft-deleted user (admin only)."""
    user = get_user_by_id(db, user_id, include_deleted=True)
    if not user:
        raise NotFoundException("User not found")
    if not user.is_deleted:
        raise BadRequestException("User is not deleted")
    return restore_user(db, user)
