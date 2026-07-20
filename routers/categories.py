from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from database import get_db
from models import Category, Product
from schemas import CategoryCreate, CategoryUpdate, CategoryResponse

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("", response_model=List[CategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    categories = db.query(
        Category.id,
        Category.name,
        Category.icon,
        func.count(Product.id).label("product_count")
    ).outerjoin(Product, Product.category_id == Category.id
    ).group_by(Category.id).all()

    return [
        CategoryResponse(
            id=c.id, name=c.name, icon=c.icon, product_count=c.product_count
        )
        for c in categories
    ]


@router.post("", response_model=CategoryResponse, status_code=201)
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
    existing = db.query(Category).filter(Category.name == data.name).first()
    if existing:
        raise HTTPException(400, "Kategoria o tej nazwie już istnieje")
    cat = Category(name=data.name, icon=data.icon)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return CategoryResponse(id=cat.id, name=cat.name, icon=cat.icon, product_count=0)


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(category_id: int, data: CategoryUpdate, db: Session = Depends(get_db)):
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(404, "Kategoria nie znaleziona")
    if data.name is not None:
        cat.name = data.name
    if data.icon is not None:
        cat.icon = data.icon
    db.commit()
    db.refresh(cat)
    product_count = db.query(func.count(Product.id)).filter(Product.category_id == category_id).scalar() or 0
    return CategoryResponse(id=cat.id, name=cat.name, icon=cat.icon, product_count=product_count)


@router.delete("/{category_id}", status_code=204)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(404, "Kategoria nie znaleziona")
    db.delete(cat)
    db.commit()
