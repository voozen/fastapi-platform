from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select

from app.REST.model.product_orm import ProductORM
from app.REST.model.category_orm import CategoryORM
from app.REST.data.database import Base, engine


def create_tables() -> None:
    import app.identity.model.user_orm  # noqa: F401
    import app.identity.model.user_session_orm  # noqa: F401
    import app.notifications.model.notification_orm  # noqa: F401
    import app.cart.model.cart_draft_orm  # noqa: F401
    import app.cart.model.cart_draft_item_orm  # noqa: F401
    import app.cart.model.order_orm  # noqa: F401
    import app.cart.model.order_item_orm  # noqa: F401
    import app.cart.model.processed_command_orm  # noqa: F401

    Base.metadata.create_all(bind=engine)


def get_products(db: Session):
    query = (
        select(ProductORM)
        .options(joinedload(ProductORM.category))
    )
    result = db.execute(query)
    return result.scalars().all()


def get_product(db: Session, product_id: int):
    query = (
        select(ProductORM)
        .where(ProductORM.product_id == product_id)
        .options(joinedload(ProductORM.category))
    )
    result = db.execute(query)
    return result.scalars().first()


def get_product_by_name(db: Session, product_name: str):
    query = select(ProductORM).where(ProductORM.product_name == product_name)
    result = db.execute(query)
    return result.scalars().first()


def add_product(db: Session, product: ProductORM):
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def save_product(db: Session, product: ProductORM):
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product: ProductORM):
    db.delete(product)
    db.commit()
