from typing import Optional, List

from sqlalchemy.orm import Session, joinedload

from app.models.product import Product, Tag
from app.schemas.product import ProductCreate, ProductUpdate


def _get_or_create_tags(db: Session, tag_names: Optional[List[str]]) -> List[Tag]:
    tags = []
    for name in tag_names or []:
        name = name.strip().lower()
        if not name:
            continue
        tag = db.query(Tag).filter(Tag.name == name).first()
        if not tag:
            tag = Tag(name=name)
            db.add(tag)
            db.flush()
        tags.append(tag)
    return tags


def create_product(db: Session, data: ProductCreate) -> Product:
    payload = data.model_dump(exclude={"tag_names"})
    product = Product(**payload)
    product.tags = _get_or_create_tags(db, data.tag_names)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_product(db: Session, product_id: int, include_deleted: bool = False) -> Optional[Product]:
    q = db.query(Product).options(joinedload(Product.tags)).filter(Product.id == product_id)
    if not include_deleted:
        q = q.filter(Product.is_deleted == False)  # noqa: E712
    return q.first()


def list_products(
    db: Session,
    page: int = 1,
    page_size: int = 10,
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
):
    query = db.query(Product).options(joinedload(Product.tags)).filter(Product.is_deleted == False)  # noqa: E712

    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    sort_column = getattr(Product, sort_by, Product.created_at)
    query = query.order_by(sort_column.asc() if sort_order == "asc" else sort_column.desc())

    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def update_product(db: Session, product: Product, data: ProductUpdate) -> Product:
    payload = data.model_dump(exclude_unset=True, exclude={"tag_names"})
    for field, value in payload.items():
        setattr(product, field, value)
    if data.tag_names is not None:
        product.tags = _get_or_create_tags(db, data.tag_names)
    db.commit()
    db.refresh(product)
    return product


def set_product_image(db: Session, product: Product, image_url: str) -> Product:
    product.image_url = image_url
    db.commit()
    db.refresh(product)
    return product


def soft_delete_product(db: Session, product: Product) -> Product:
    product.is_deleted = True
    db.commit()
    db.refresh(product)
    return product


def restore_product(db: Session, product: Product) -> Product:
    product.is_deleted = False
    db.commit()
    db.refresh(product)
    return product
