from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict

from app.models.order import OrderStatusEnum


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)


class OrderCreate(BaseModel):
    items: List[OrderItemCreate] = Field(..., min_length=1)


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity: int
    unit_price: float


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: OrderStatusEnum
    total_amount: float
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemOut] = []


class OrderUpdate(BaseModel):
    status: OrderStatusEnum


class OrderStatusUpdate(BaseModel):
    status: OrderStatusEnum
