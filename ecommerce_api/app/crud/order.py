from typing import Optional

from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import BadRequestException, NotFoundException, ConflictException
from app.db.database import db_transaction
from app.models.order import Order, OrderItem, OrderStatusEnum
from app.models.product import Product
from app.schemas.order import OrderCreate


def create_order(db: Session, user_id: int, data: OrderCreate) -> Order:
    """Creates an order and its items inside a single DB transaction.
    If any product is missing/out of stock, the whole transaction is
    rolled back and no partial order is persisted."""

    order = Order(user_id=user_id, status=OrderStatusEnum.pending, total_amount=0.0)

    try:
        with db_transaction(db):
            db.add(order)
            db.flush()  # get order.id without committing

            total = 0.0
            for item in data.items:
                product = (
                    db.query(Product)
                    .filter(Product.id == item.product_id, Product.is_deleted == False)  # noqa: E712
                    .with_for_update(read=False)
                    .first()
                )
                if not product:
                    raise NotFoundException(f"Product with id {item.product_id} not found")
                if product.stock < item.quantity:
                    raise ConflictException(
                        f"Insufficient stock for product '{product.name}'. Available: {product.stock}"
                    )

                product.stock -= item.quantity
                line_total = product.price * item.quantity
                total += line_total

                db.add(
                    OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        quantity=item.quantity,
                        unit_price=product.price,
                    )
                )

            order.total_amount = total
    except Exception:
        # db_transaction already rolled back; re-raise for the API layer
        raise

    db.refresh(order)
    return order


def get_order(db: Session, order_id: int) -> Optional[Order]:
    return (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order_id)
        .first()
    )


def list_orders_for_user(db: Session, user_id: Optional[int], page: int = 1, page_size: int = 10,
                          status: Optional[OrderStatusEnum] = None):
    query = db.query(Order).options(joinedload(Order.items))
    if user_id is not None:
        query = query.filter(Order.user_id == user_id)
    if status:
        query = query.filter(Order.status == status)
    query = query.order_by(Order.created_at.desc())
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def update_order_status(db: Session, order: Order, new_status: OrderStatusEnum) -> Order:
    if order.status == OrderStatusEnum.cancelled:
        raise BadRequestException("Cannot update a cancelled order")
    if order.status == OrderStatusEnum.completed and new_status != OrderStatusEnum.completed:
        raise BadRequestException("Cannot change status of a completed order")

    order.status = new_status
    db.commit()
    db.refresh(order)
    return order


def cancel_order(db: Session, order: Order) -> Order:
    if order.status in (OrderStatusEnum.completed, OrderStatusEnum.cancelled):
        raise BadRequestException(f"Order already {order.status.value}, cannot cancel")

    try:
        with db_transaction(db):
            # restore stock for each item
            for item in order.items:
                product = db.query(Product).filter(Product.id == item.product_id).with_for_update().first()
                if product:
                    product.stock += item.quantity
            order.status = OrderStatusEnum.cancelled
    except Exception:
        raise

    db.refresh(order)
    return order
