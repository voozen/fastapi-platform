from sqlalchemy.orm import Session

from app.REST.data.product_history_repository import (
    add_product_history,
    get_product_history_by_product_id,
)
from app.REST.data.product_repository import (
    get_products,
    get_product,
    get_product_by_name,
    add_product,
    save_product,
    delete_product,
)
from app.REST.model.product_history_orm import ProductHistoryORM
from app.REST.model.product_orm import ProductORM
from app.REST.model.product_schema import ProductCreate
from app.REST.service.product_validators import (
    validate_product_name_length,
    validate_product_name_alphanumeric,
    validate_product_name_unique,
    validate_category_exists,
    validate_price_range,
    validate_quantity_non_negative,
    validate_product_name_forbidden,
)


def _validate_product_full_data(db: Session, payload: ProductCreate, product_id: int = None):
    """
    Prywatna metoda pomocnicza do pełnej walidacji danych produktu (Zasada DRY).
    Konsoliduje reguły wymagane przy operacjach POST i PUT.
    """
    validate_product_name_length(payload.product_name)
    validate_product_name_alphanumeric(payload.product_name)
    validate_product_name_unique(db, payload.product_name, product_id)
    validate_product_name_forbidden(db, payload.product_name)

    category = validate_category_exists(db, payload.category_id)

    validate_price_range(category, payload.price)
    validate_quantity_non_negative(payload.quantity)

    return category


def _build_product_snapshot(product: ProductORM) -> dict:
    cat = product.category
    return {
        "product_id": product.product_id,
        "product_name": product.product_name,
        "price": float(product.price),
        "quantity": product.quantity,
        "category": {
            "id": cat.id,
            "name": cat.name,
            "min_price": float(cat.min_price),
            "max_price": float(cat.max_price),
        },
    }


def _save_product_history(
    db: Session,
    product_id: int,
    previous_state: dict,
    current_state: dict,
    action: str,
):
    entry = ProductHistoryORM(
        product_id=product_id,
        action=action,
        previous_state=previous_state,
        current_state=current_state,
    )
    return add_product_history(db, entry)


def list_products(db: Session):
    return get_products(db)


def get_product_service(db: Session, product_id: int):
    return get_product(db, product_id)


def list_product_history(db: Session, product_id: int):
    return get_product_history_by_product_id(db, product_id)


def create_product(db: Session, payload: ProductCreate):
    _validate_product_full_data(db, payload)

    product = ProductORM(
        product_name=payload.product_name,
        category_id=payload.category_id,
        price=payload.price,
        quantity=payload.quantity,
    )

    created = add_product(db, product)
    current_state = _build_product_snapshot(created)
    _save_product_history(
        db,
        product_id=created.product_id,
        previous_state={},
        current_state=current_state,
        action="CREATE",
    )
    return created


def replace_product(db: Session, product_id: int, payload: ProductCreate):
    product = get_product(db, product_id)
    if product is None:
        return None

    previous_state = _build_product_snapshot(product)

    _validate_product_full_data(db, payload, product_id)

    product.product_name = payload.product_name
    product.category_id = payload.category_id
    product.price = payload.price
    product.quantity = payload.quantity

    updated = save_product(db, product)
    current_state = _build_product_snapshot(updated)
    _save_product_history(
        db,
        product_id=updated.product_id,
        previous_state=previous_state,
        current_state=current_state,
        action="REPLACE",
    )
    return updated


def remove_product(db: Session, product_id: int):
    product = get_product(db, product_id)
    if product is None:
        return False

    previous_state = _build_product_snapshot(product)
    _save_product_history(
        db,
        product_id=product.product_id,
        previous_state=previous_state,
        current_state={},
        action="DELETE",
    )

    delete_product(db, product)
    return True
