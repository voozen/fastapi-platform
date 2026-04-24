from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, computed_field, field_validator


class CartItemCreate(BaseModel):
    product_id: int
    quantity: int

    @field_validator("quantity")
    @classmethod
    def quantity_must_be_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("Ilość musi być większa od zera.")
        return v


class CartItemUpdate(BaseModel):
    quantity: int

    @field_validator("quantity")
    @classmethod
    def quantity_must_be_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("Ilość musi być większa od zera.")
        return v


class CartProductResponse(BaseModel):
    product_id: int
    product_name: str
    price: Decimal
    quantity: int

    model_config = ConfigDict(from_attributes=True)


class CartDraftItemResponse(BaseModel):
    id: int
    product: CartProductResponse
    quantity: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CartDraftResponse(BaseModel):
    id: int
    user_id: int
    items: list[CartDraftItemResponse]
    items_count: int
    total_price: Decimal
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    price: Decimal
    quantity: int

    @computed_field
    @property
    def subtotal(self) -> Decimal:
        return self.price * self.quantity

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    id: int
    user_id: int
    order_number: str
    status: str
    items_count: int
    total_price: Decimal
    created_at: datetime
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)


class OrderListItemResponse(BaseModel):
    id: int
    order_number: str
    status: str
    items_count: int
    total_price: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
