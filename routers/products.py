from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import date, timedelta
from database import get_db
from models import Product, Category
from schemas import ProductCreate, ProductUpdate, ProductResponse

router = APIRouter(prefix="/api/products", tags=["products"])


def _to_response(p: Product) -> ProductResponse:
    return ProductResponse(
        id=p.id,
        name=p.name,
        category_id=p.category_id,
        quantity=p.quantity,
        unit=p.unit,
        expiry_date=p.expiry_date,
        notes=p.notes,
        added_date=p.added_date,
        category_name=p.category.name if p.category else "",
        category_icon=p.category.icon if p.category else "📦",
    )


@router.get("", response_model=List[ProductResponse])
def list_products(
    category_id: Optional[int] = Query(None),
    expiring_soon: Optional[bool] = Query(False),
    db: Session = Depends(get_db),
):
    query = db.query(Product)

    if category_id is not None:
        query = query.filter(Product.category_id == category_id)

    if expiring_soon:
        today = date.today()
        soon = today + timedelta(days=7)
        query = query.filter(Product.expiry_date.isnot(None))
        query = query.filter(Product.expiry_date.between(today, soon))
        query = query.order_by(Product.expiry_date.asc())
    else:
        query = query.order_by(Product.expiry_date.asc().nullslast())

    products = query.all()
    return [_to_response(p) for p in products]


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    cat = db.query(Category).filter(Category.id == data.category_id).first()
    if not cat:
        raise HTTPException(400, "Kategoria nie istnieje")
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return _to_response(product)


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, data: ProductUpdate, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(404, "Produkt nie znaleziony")
    update_data = data.model_dump(exclude_unset=True)
    if "category_id" in update_data:
        cat = db.query(Category).filter(Category.id == data.category_id).first()
        if not cat:
            raise HTTPException(400, "Kategoria nie istnieje")
    for key, val in update_data.items():
        setattr(product, key, val)
    db.commit()
    db.refresh(product)
    return _to_response(product)


@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(404, "Produkt nie znaleziony")
    db.delete(product)
    db.commit()
