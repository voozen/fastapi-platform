from datetime import datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.REST.data.product_repository import get_product
from app.cart.data.cart_repository import (
    add_draft_item,
    delete_draft_item,
    get_draft_item_by_draft_and_product,
    get_draft_item_by_id,
    get_or_create_draft,
    update_draft_item_quantity,
)
from app.cart.model.cart_draft_orm import CartDraftORM
from app.cart.model.cart_schema import (
    CartDraftItemResponse,
    CartDraftResponse,
    CartItemCreate,
    CartItemUpdate,
)
from app.cart.service.cart_exceptions import (
    CartConflictError,
    CartNotFoundError,
    CartValidationError,
)


def _calculate_total_price(draft: CartDraftORM) -> Decimal:
    total = Decimal("0.00")
    for item in draft.items:
        if item.product is not None:
            total += item.product.price * item.quantity
    return total


def _build_draft_response(draft: CartDraftORM) -> CartDraftResponse:
    return CartDraftResponse(
        id=draft.id,
        user_id=draft.user_id,
        items=[
            CartDraftItemResponse.model_validate(item)
            for item in draft.items
        ],
        items_count=len(draft.items),
        total_price=_calculate_total_price(draft),
        created_at=draft.created_at,
        updated_at=draft.updated_at,
    )


def get_current_cart(
    db: Session,
    user_id: int,
) -> CartDraftResponse:
    draft = get_or_create_draft(db, user_id)
    return _build_draft_response(draft)


def add_product_to_cart(
    db: Session,
    user_id: int,
    payload: CartItemCreate,
) -> CartDraftResponse:
    draft = get_or_create_draft(db, user_id)

    product = get_product(db, payload.product_id)
    if product is None:
        raise CartNotFoundError("Produkt o podanym identyfikatorze nie istnieje.")

    existing_item = get_draft_item_by_draft_and_product(
        db=db,
        draft_id=draft.id,
        product_id=payload.product_id,
    )
    if existing_item is not None:
        raise CartConflictError("Ten produkt jest już w koszyku.")

    if payload.quantity > product.quantity:
        raise CartValidationError(
            f"Nie można dodać {payload.quantity} szt. — dostępnych jest tylko {product.quantity} szt."
        )

    add_draft_item(
        db=db,
        draft_id=draft.id,
        product_id=payload.product_id,
        quantity=payload.quantity,
    )

    draft.updated_at = datetime.now()
    db.add(draft)
    db.commit()

    refreshed_draft = get_or_create_draft(db, user_id)
    return _build_draft_response(refreshed_draft)


def update_cart_item(
    db: Session,
    user_id: int,
    item_id: int,
    payload: CartItemUpdate,
) -> CartDraftResponse:
    draft = get_or_create_draft(db, user_id)

    item = get_draft_item_by_id(db, item_id)
    if item is None:
        raise CartNotFoundError("Pozycja koszyka nie istnieje.")

    if item.draft_id != draft.id:
        raise CartNotFoundError("Pozycja nie należy do koszyka aktualnego użytkownika.")

    product = get_product(db, item.product_id)
    if product is None:
        raise CartNotFoundError("Produkt przypisany do pozycji nie istnieje.")

    if payload.quantity > product.quantity:
        raise CartValidationError(
            f"Nie można ustawić ilości {payload.quantity} szt. — dostępnych jest tylko {product.quantity} szt."
        )

    update_draft_item_quantity(db=db, item=item, quantity=payload.quantity)

    draft.updated_at = datetime.now()
    db.add(draft)
    db.commit()

    refreshed_draft = get_or_create_draft(db, user_id)
    return _build_draft_response(refreshed_draft)


def remove_product_from_cart(
    db: Session,
    user_id: int,
    item_id: int,
) -> None:
    draft = get_or_create_draft(db, user_id)

    item = get_draft_item_by_id(db, item_id)
    if item is None:
        raise CartNotFoundError("Pozycja koszyka nie istnieje.")

    if item.draft_id != draft.id:
        raise CartNotFoundError("Pozycja nie należy do koszyka aktualnego użytkownika.")

    delete_draft_item(db, item)

    draft.updated_at = datetime.now()
    db.add(draft)
    db.commit()


