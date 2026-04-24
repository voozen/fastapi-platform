from app.cart.model.order_status import OrderStatus
from app.cart.service.cart_exceptions import CartValidationError

ALLOWED_STATUS_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {
        OrderStatus.COMPLETED,
        OrderStatus.CANCELLED,
    },
    OrderStatus.COMPLETED: set(),
    OrderStatus.CANCELLED: set(),
}


def validate_status_transition(
    current_status: str,
    new_status: OrderStatus,
) -> None:
    try:
        current = OrderStatus(current_status)
    except ValueError:
        raise CartValidationError(
            f"Nieznany aktualny status zamówienia: {current_status}."
        )

    allowed = ALLOWED_STATUS_TRANSITIONS.get(current, set())

    if new_status not in allowed:
        raise CartValidationError(
            f"Nie można zmienić statusu z {current_status} na {new_status.value}."
        )
