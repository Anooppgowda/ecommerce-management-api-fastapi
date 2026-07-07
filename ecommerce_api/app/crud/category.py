from typing import Optional

from sqlalchemy.orm import Session

from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


def create_category(db: Session, data: CategoryCreate) -> Category:
    category = Category(**data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def get_category(db: Session, category_id: int, include_deleted: bool = False) -> Optional[Category]:
    q = db.query(Category).filter(Category.id == category_id)
    if not include_deleted:
        q = q.filter(Category.is_deleted == False)  # noqa: E712
    return q.first()


def list_categories(db: Session, page: int = 1, page_size: int = 10, search: Optional[str] = None):
    query = db.query(Category).filter(Category.is_deleted == False)  # noqa: E712
    if search:
        query = query.filter(Category.name.ilike(f"%{search}%"))
    total = query.count()
    items = query.order_by(Category.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def update_category(db: Session, category: Category, data: CategoryUpdate) -> Category:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(category, field, value)
    db.commit()
    db.refresh(category)
    return category


def soft_delete_category(db: Session, category: Category) -> Category:
    category.is_deleted = True
    db.commit()
    db.refresh(category)
    return category


def restore_category(db: Session, category: Category) -> Category:
    category.is_deleted = False
    db.commit()
    db.refresh(category)
    return category
