from datetime import datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.cart.data.cart_repository import (
    add_order,
    add_order_item,
    clear_draft_items,
    get_or_create_draft,
)
from app.cart.model.cart_draft_orm import CartDraftORM
from app.cart.model.cart_schema import OrderResponse
from app.cart.model.order_item_orm import OrderItemORM
from app.cart.model.order_orm import OrderORM
from app.cart.service.cart_exceptions import CartValidationError
from app.cart.service.checkout_command import CheckoutCommand


def _generate_order_number(order_id: int) -> str:
    today = datetime.now().strftime("%Y%m%d")
    return f"ZAM-{today}-{order_id:06d}"


def _get_valid_draft(
    db: Session,
    user_id: int,
) -> CartDraftORM:
    draft = get_or_create_draft(db, user_id)
    if not draft.items:
        raise CartValidationError("Nie można złożyć zamówienia z pustego koszyka.")
    return draft


def _calculate_items_count(draft: CartDraftORM) -> int:
    return len(draft.items)


def _calculate_total_price(draft: CartDraftORM) -> Decimal:
    total = Decimal("0.00")
    for item in draft.items:
        total += item.product.price * item.quantity
    return total


def _create_order(
    db: Session,
    user_id: int,
    items_count: int,
    total_price: Decimal,
) -> OrderORM:
    order = OrderORM(
        user_id=user_id,
        order_number="TEMP",
        status="PENDING",
        items_count=items_count,
        total_price=total_price,
    )

    order = add_order(db, order)

    order.order_number = _generate_order_number(order.id)
    db.add(order)
    db.commit()
    db.refresh(order)

    return order


def _create_order_items(
    db: Session,
    order_id: int,
    draft: CartDraftORM,
) -> None:
    for item in draft.items:
        product = item.product

        order_item = OrderItemORM(
            order_id=order_id,
            product_id=product.product_id,
            product_name=product.product_name,
            price=product.price,
            quantity=item.quantity,
        )

        add_order_item(db, order_item)


def _reduce_stock(
    db: Session,
    draft: CartDraftORM,
) -> None:
    for item in draft.items:
        product = item.product
        product.quantity -= item.quantity
        db.add(product)
    db.commit()


def _build_order_response(
    db: Session,
    order: OrderORM,
) -> OrderResponse:
    db.refresh(order)
    return OrderResponse.model_validate(order)


def handle_checkout(
    db: Session,
    command: CheckoutCommand,
) -> OrderResponse:
    draft = _get_valid_draft(db, command.user_id)

    items_count = _calculate_items_count(draft)
    total_price = _calculate_total_price(draft)

    order = _create_order(
        db=db,
        user_id=command.user_id,
        items_count=items_count,
        total_price=total_price,
    )

    _create_order_items(db=db, order_id=order.id, draft=draft)
    _reduce_stock(db=db, draft=draft)
    clear_draft_items(db, draft.id)

    return _build_order_response(db, order)
