import os
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, UploadFile, File
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_admin
from app.core.config import settings
from app.core.exceptions import NotFoundException, BadRequestException
from app.crud.product import (
    create_product, get_product, list_products, update_product,
    set_product_image, soft_delete_product, restore_product,
)
from app.db.database import get_db
from app.models.user import User
from app.schemas.common import PaginatedResponse, MessageResponse
from app.schemas.product import ProductCreate, ProductUpdate, ProductOut
from app.utils.pagination import PaginationParams, build_paginated_response

router = APIRouter(prefix="/products", tags=["Products"])

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_IMAGE_SIZE_MB = 5


@router.get("", response_model=PaginatedResponse[ProductOut])
def get_products(
    pagination: PaginationParams = Depends(),
    search: Optional[str] = Query(None, description="Search by product name"),
    category_id: Optional[int] = Query(None),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    sort_by: str = Query("created_at", description="id | name | price | stock | created_at"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    items, total = list_products(
        db, pagination.page, pagination.page_size, search, category_id,
        min_price, max_price, sort_by, sort_order,
    )
    return build_paginated_response(items, total, pagination.page, pagination.page_size)


@router.post("", response_model=ProductOut, status_code=201)
def create_new_product(payload: ProductCreate, db: Session = Depends(get_db),
                        _: User = Depends(get_current_active_admin)):
    return create_product(db, payload)


@router.get("/{product_id}", response_model=ProductOut)
def get_single_product(product_id: int, db: Session = Depends(get_db)):
    product = get_product(db, product_id)
    if not product:
        raise NotFoundException("Product not found")
    return product


@router.put("/{product_id}", response_model=ProductOut)
def update_existing_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db),
                             _: User = Depends(get_current_active_admin)):
    product = get_product(db, product_id)
    if not product:
        raise NotFoundException("Product not found")
    return update_product(db, product, payload)


@router.post("/{product_id}/upload-image", response_model=ProductOut)
def upload_product_image(product_id: int, file: UploadFile = File(...), db: Session = Depends(get_db),
                          _: User = Depends(get_current_active_admin)):
    product = get_product(db, product_id)
    if not product:
        raise NotFoundException("Product not found")

    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise BadRequestException("Only JPEG, PNG or WEBP images are allowed")

    file_bytes = file.file.read()
    if len(file_bytes) > MAX_IMAGE_SIZE_MB * 1024 * 1024:
        raise BadRequestException(f"Image must be smaller than {MAX_IMAGE_SIZE_MB}MB")

    ext = os.path.splitext(file.filename)[1] or ".jpg"
    unique_name = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_name)

    with open(file_path, "wb") as f:
        f.write(file_bytes)

    image_url = f"/static/uploads/products/{unique_name}"
    return set_product_image(db, product, image_url)


@router.delete("/{product_id}", response_model=MessageResponse)
def delete_product(product_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_active_admin)):
    product = get_product(db, product_id)
    if not product:
        raise NotFoundException("Product not found")
    soft_delete_product(db, product)
    return MessageResponse(message="Product soft-deleted successfully")


@router.post("/{product_id}/restore", response_model=ProductOut)
def restore_deleted_product(product_id: int, db: Session = Depends(get_db),
                             _: User = Depends(get_current_active_admin)):
    product = get_product(db, product_id, include_deleted=True)
    if not product:
        raise NotFoundException("Product not found")
    if not product.is_deleted:
        raise BadRequestException("Product is not deleted")
    return restore_product(db, product)
