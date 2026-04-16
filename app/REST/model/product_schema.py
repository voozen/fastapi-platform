from datetime import datetime
from typing import Any

from pydantic import BaseModel


class Category(BaseModel):
    id: int
    name: str
    min_price: float
    max_price: float

    class Config:
        from_attributes = True


class Product(BaseModel):
    product_id: int
    product_name: str
    price: float
    quantity: int
    category: Category

    class Config:
        from_attributes = True


class ProductCreate(BaseModel):
    product_name: str
    category_id: int
    price: float
    quantity: int


class ProductHistoryEntry(BaseModel):
    id: int
    product_id: int
    action: str
    previous_state: dict[str, Any]
    current_state: dict[str, Any]
    changed_at: datetime

    class Config:
        from_attributes = True
