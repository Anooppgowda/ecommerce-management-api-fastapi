from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_admin
from app.core.exceptions import NotFoundException, BadRequestException
from app.crud.category import (
    create_category, get_category, list_categories, update_category,
    soft_delete_category, restore_category,
)
from app.db.database import get_db
from app.models.user import User
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryOut
from app.schemas.common import PaginatedResponse, MessageResponse
from app.utils.pagination import PaginationParams, build_paginated_response

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=PaginatedResponse[CategoryOut])
def get_categories(pagination: PaginationParams = Depends(), search: Optional[str] = Query(None),
                    db: Session = Depends(get_db)):
    items, total = list_categories(db, pagination.page, pagination.page_size, search)
    return build_paginated_response(items, total, pagination.page, pagination.page_size)


@router.post("", response_model=CategoryOut, status_code=201)
def create_new_category(payload: CategoryCreate, db: Session = Depends(get_db),
                         _: User = Depends(get_current_active_admin)):
    return create_category(db, payload)


@router.get("/{category_id}", response_model=CategoryOut)
def get_single_category(category_id: int, db: Session = Depends(get_db)):
    category = get_category(db, category_id)
    if not category:
        raise NotFoundException("Category not found")
    return category


@router.put("/{category_id}", response_model=CategoryOut)
def update_existing_category(category_id: int, payload: CategoryUpdate, db: Session = Depends(get_db),
                              _: User = Depends(get_current_active_admin)):
    category = get_category(db, category_id)
    if not category:
        raise NotFoundException("Category not found")
    return update_category(db, category, payload)


@router.delete("/{category_id}", response_model=MessageResponse)
def delete_category(category_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_active_admin)):
    category = get_category(db, category_id)
    if not category:
        raise NotFoundException("Category not found")
    soft_delete_category(db, category)
    return MessageResponse(message="Category soft-deleted successfully")


@router.post("/{category_id}/restore", response_model=CategoryOut)
def restore_deleted_category(category_id: int, db: Session = Depends(get_db),
                              _: User = Depends(get_current_active_admin)):
    category = get_category(db, category_id, include_deleted=True)
    if not category:
        raise NotFoundException("Category not found")
    if not category.is_deleted:
        raise BadRequestException("Category is not deleted")
    return restore_category(db, category)
