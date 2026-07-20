from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class CategoryBase(BaseModel):
    name: str
    icon: str = "📦"


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None


class CategoryResponse(CategoryBase):
    id: int
    product_count: int = 0

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    name: str
    category_id: int
    quantity: float = 1.0
    unit: str = "szt"
    expiry_date: Optional[date] = None
    notes: str = ""


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category_id: Optional[int] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    expiry_date: Optional[date] = None
    notes: Optional[str] = None


class ProductResponse(ProductBase):
    id: int
    added_date: datetime
    category_name: str = ""
    category_icon: str = ""

    class Config:
        from_attributes = True
