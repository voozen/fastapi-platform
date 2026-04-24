from fastapi import APIRouter, Cookie, Depends, Header, HTTPException, Path, status
from sqlalchemy.orm import Session

from app.REST.data.database import get_db
from app.identity.model.user_orm import UserORM
from app.identity.service.auth_exceptions import AuthorizationError
from app.identity.service.auth_service import get_current_user
from app.cart.model.cart_schema import (
    CartDraftResponse,
    CartItemCreate,
    CartItemUpdate,
    OrderListItemResponse,
    OrderResponse,
)
from app.cart.service.cart_exceptions import (
    CartConflictError,
    CartNotFoundError,
    CartValidationError,
)
from app.cart.service.cart_service import (
    add_product_to_cart,
    get_current_cart,
    remove_product_from_cart,
    update_cart_item,
)
from app.cart.service.checkout_command import CheckoutCommand
from app.cart.service.checkout_handler import handle_checkout
from app.cart.service.complete_order_command import CompleteOrderCommand
from app.cart.service.complete_order_handler import handle_complete_order
from app.cart.service.order_query_service import get_order_details, list_orders

router = APIRouter(tags=["Cart"])


def get_current_user_dependency(
    auth_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> UserORM:
    if auth_token is None:
        raise HTTPException(status_code=401, detail="Brak aktywnej sesji.")

    try:
        return get_current_user(db, auth_token)
    except AuthorizationError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get(
    "/cart",
    response_model=CartDraftResponse,
    status_code=status.HTTP_200_OK,
)
def get_cart_endpoint(
    user: UserORM = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    return get_current_cart(db=db, user_id=user.id)


@router.post(
    "/cart/items",
    response_model=CartDraftResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_cart_item_endpoint(
    payload: CartItemCreate,
    user: UserORM = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    try:
        return add_product_to_cart(db=db, user_id=user.id, payload=payload)
    except CartNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except CartConflictError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except CartValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.patch(
    "/cart/items/{item_id}",
    response_model=CartDraftResponse,
    status_code=status.HTTP_200_OK,
)
def update_cart_item_endpoint(
    payload: CartItemUpdate,
    item_id: int = Path(..., gt=0),
    user: UserORM = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    try:
        return update_cart_item(db=db, user_id=user.id, item_id=item_id, payload=payload)
    except CartNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except CartValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.delete(
    "/cart/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_cart_item_endpoint(
    item_id: int = Path(..., gt=0),
    user: UserORM = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    try:
        remove_product_from_cart(db=db, user_id=user.id, item_id=item_id)
        return
    except CartNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post(
    "/cart/checkout",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def checkout_endpoint(
    user: UserORM = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    command = CheckoutCommand(user_id=user.id)
    try:
        return handle_checkout(db=db, command=command)
    except CartValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/orders",
    response_model=list[OrderListItemResponse],
    status_code=status.HTTP_200_OK,
)
def list_orders_endpoint(
    user: UserORM = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    return list_orders(db=db, user_id=user.id)


@router.get(
    "/orders/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
)
def get_order_endpoint(
    order_id: int = Path(..., gt=0),
    user: UserORM = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    try:
        return get_order_details(db=db, user_id=user.id, order_id=order_id)
    except CartNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post(
    "/orders/{order_id}/complete",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
)
def complete_order_endpoint(
    order_id: int = Path(..., gt=0),
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    user: UserORM = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    command = CompleteOrderCommand(
        user_id=user.id,
        order_id=order_id,
        idempotency_key=idempotency_key,
        completed_by=user.email,
    )
    try:
        return handle_complete_order(db=db, command=command)
    except CartNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except CartValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))
