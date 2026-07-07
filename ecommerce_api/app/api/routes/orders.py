from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_current_active_admin
from app.core.exceptions import NotFoundException, ForbiddenException
from app.crud.order import (
    create_order, get_order, list_orders_for_user, update_order_status, cancel_order,
)
from app.db.database import get_db
from app.models.order import OrderStatusEnum
from app.models.user import User, RoleEnum
from app.schemas.common import PaginatedResponse, MessageResponse
from app.schemas.order import OrderCreate, OrderOut, OrderStatusUpdate
from app.utils.pagination import PaginationParams, build_paginated_response

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("", response_model=OrderOut, status_code=201)
def place_order(payload: OrderCreate, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    """Create a new order for the logged-in user.
    Runs inside a DB transaction: stock is deducted and order items are
    created atomically; any failure rolls back the entire order."""
    return create_order(db, current_user.id, payload)


@router.get("", response_model=PaginatedResponse[OrderOut])
def order_history(
    pagination: PaginationParams = Depends(),
    status: Optional[OrderStatusEnum] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Order history. Regular users see only their own orders;
    admins can see every order in the system."""
    user_filter = None if current_user.role == RoleEnum.admin else current_user.id
    items, total = list_orders_for_user(db, user_filter, pagination.page, pagination.page_size, status)
    return build_paginated_response(items, total, pagination.page, pagination.page_size)


@router.get("/{order_id}", response_model=OrderOut)
def get_single_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = get_order(db, order_id)
    if not order:
        raise NotFoundException("Order not found")
    if current_user.role != RoleEnum.admin and order.user_id != current_user.id:
        raise ForbiddenException("You cannot view another user's order")
    return order


@router.put("/{order_id}/status", response_model=OrderOut)
def change_order_status(order_id: int, payload: OrderStatusUpdate, db: Session = Depends(get_db),
                         _: User = Depends(get_current_active_admin)):
    """Admin-only: move an order through its lifecycle (confirmed/shipped/completed)."""
    order = get_order(db, order_id)
    if not order:
        raise NotFoundException("Order not found")
    return update_order_status(db, order, payload.status)


@router.post("/{order_id}/cancel", response_model=OrderOut)
def cancel_existing_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """User cancels their own order (or admin cancels any order).
    Stock is restored inside a single transaction."""
    order = get_order(db, order_id)
    if not order:
        raise NotFoundException("Order not found")
    if current_user.role != RoleEnum.admin and order.user_id != current_user.id:
        raise ForbiddenException("You cannot cancel another user's order")
    return cancel_order(db, order)
