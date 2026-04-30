import uuid

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _unique_email() -> str:
    return f"user_{uuid.uuid4().hex[:8]}@example.com"


def _register_and_login(client, email: str) -> str:
    """Rejestruje użytkownika i zwraca token sesji."""
    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "StrongPass1!",
            "confirm_password": "StrongPass1!",
            "first_name": "Jan",
            "last_name": "Kowalski",
        },
    )
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "StrongPass1!"},
    )
    assert login_response.status_code == 200
    return login_response.cookies.get("auth_token")


def _create_product(client, name: str | None = None, quantity: int = 10) -> dict:
    """Tworzy produkt przez API i zwraca jego dane."""
    product_name = name or uuid.uuid4().hex[:12]
    response = client.post(
        "/api/v1/products",
        json={
            "product_name": product_name,
            "category_id": 1,
            "price": 99.99,
            "quantity": quantity,
        },
    )
    assert response.status_code == 201
    return response.json()


def _add_to_cart(client, token: str, product_id: int, quantity: int = 1) -> dict:
    response = client.post(
        "/api/v1/cart/items",
        json={"product_id": product_id, "quantity": quantity},
        cookies={"auth_token": token},
    )
    assert response.status_code == 201
    return response.json()


def _checkout(client, token: str) -> dict:
    response = client.post(
        "/api/v1/cart/checkout",
        cookies={"auth_token": token},
    )
    assert response.status_code == 201
    return response.json()


def _complete_order(
    client,
    token: str,
    order_id: int,
    idempotency_key: str,
) -> tuple[int, dict]:
    response = client.post(
        f"/api/v1/orders/{order_id}/complete",
        cookies={"auth_token": token},
        headers={"Idempotency-Key": idempotency_key},
    )
    return response.status_code, response.json()


# ---------------------------------------------------------------------------
# Testy rejestracji i logowania
# ---------------------------------------------------------------------------

def test_register_and_login(client):
    email = _unique_email()
    token = _register_and_login(client, email)
    assert token is not None


# ---------------------------------------------------------------------------
# Testy koszyka
# ---------------------------------------------------------------------------

def test_add_product_to_cart(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)

    cart = _add_to_cart(client, token, product["product_id"])

    assert cart["items_count"] == 1
    assert cart["items"][0]["product"]["product_id"] == product["product_id"]


def test_cart_get_returns_empty_cart(client):
    token = _register_and_login(client, _unique_email())

    response = client.get("/api/v1/cart", cookies={"auth_token": token})

    assert response.status_code == 200
    data = response.json()
    assert data["items_count"] == 0
    assert data["items"] == []


# ---------------------------------------------------------------------------
# Testy checkout
# ---------------------------------------------------------------------------

def test_checkout_creates_order(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"], quantity=2)

    order = _checkout(client, token)

    assert order["status"] == "PENDING"
    assert order["items_count"] == 1
    assert order["order_number"].startswith("ZAM-")
    assert len(order["items"]) == 1


def test_checkout_clears_cart(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"])
    _checkout(client, token)

    cart_response = client.get("/api/v1/cart", cookies={"auth_token": token})
    assert cart_response.status_code == 200
    assert cart_response.json()["items_count"] == 0


def test_checkout_fails_on_empty_cart(client):
    token = _register_and_login(client, _unique_email())

    response = client.post("/api/v1/cart/checkout", cookies={"auth_token": token})

    assert response.status_code == 400


# ---------------------------------------------------------------------------
# Testy zamówień
# ---------------------------------------------------------------------------

def test_list_orders_returns_created_order(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"])
    order = _checkout(client, token)

    response = client.get("/api/v1/orders", cookies={"auth_token": token})

    assert response.status_code == 200
    orders = response.json()
    assert len(orders) == 1
    assert orders[0]["id"] == order["id"]
    assert orders[0]["status"] == "PENDING"


def test_get_order_details(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"])
    order = _checkout(client, token)

    response = client.get(
        f"/api/v1/orders/{order['id']}",
        cookies={"auth_token": token},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == order["id"]
    assert data["status"] == "PENDING"
    assert len(data["items"]) == 1


# ---------------------------------------------------------------------------
# Testy zakończenia zamówienia (State Machine + Idempotencja)
# ---------------------------------------------------------------------------

def test_complete_order_changes_status_to_completed(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"])
    order = _checkout(client, token)

    status_code, data = _complete_order(
        client, token, order["id"], "complete-test-001"
    )

    assert status_code == 200
    assert data["status"] == "COMPLETED"
    assert data["id"] == order["id"]


def test_complete_order_idempotency_same_key_returns_same_result(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"])
    order = _checkout(client, token)

    key = f"idem-{uuid.uuid4().hex}"

    status_code_1, data_1 = _complete_order(client, token, order["id"], key)
    status_code_2, data_2 = _complete_order(client, token, order["id"], key)

    assert status_code_1 == 200
    assert status_code_2 == 200
    assert data_1["status"] == "COMPLETED"
    assert data_2["status"] == "COMPLETED"
    assert data_1["id"] == data_2["id"]


def test_complete_order_state_machine_blocks_second_completion_with_different_key(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"])
    order = _checkout(client, token)

    status_code_1, _ = _complete_order(
        client, token, order["id"], "first-key-001"
    )
    assert status_code_1 == 200

    status_code_2, data_2 = _complete_order(
        client, token, order["id"], "second-key-002"
    )

    assert status_code_2 == 422
    assert "COMPLETED" in data_2["detail"]


def test_complete_order_requires_idempotency_key_header(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"])
    order = _checkout(client, token)

    response = client.post(
        f"/api/v1/orders/{order['id']}/complete",
        cookies={"auth_token": token},
    )

    assert response.status_code == 422


def test_complete_order_returns_404_for_nonexistent_order(client):
    token = _register_and_login(client, _unique_email())

    status_code, data = _complete_order(client, token, 999999, "key-notfound")

    assert status_code == 404


def test_complete_order_requires_authentication(client):
    response = client.post(
        "/api/v1/orders/1/complete",
        headers={"Idempotency-Key": "test-key"},
    )

    assert response.status_code == 401


# ---------------------------------------------------------------------------
# Testy integracji z powiadomieniami
# ---------------------------------------------------------------------------

def test_complete_order_creates_email_and_push_notifications(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"])
    order = _checkout(client, token)

    notifications_before = client.get("/api/v1/notifications").json()
    count_before = len(notifications_before)

    _complete_order(client, token, order["id"], f"notif-test-{uuid.uuid4().hex}")

    notifications_after = client.get("/api/v1/notifications").json()
    new_notifications = notifications_after[count_before:]

    assert len(new_notifications) == 2

    channels = {n["channel"] for n in new_notifications}
    assert "EMAIL" in channels
    assert "PUSH" in channels


def test_idempotent_complete_does_not_create_duplicate_notifications(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"])
    order = _checkout(client, token)

    key = f"idem-notif-{uuid.uuid4().hex}"

    notifications_before = client.get("/api/v1/notifications").json()
    count_before = len(notifications_before)

    _complete_order(client, token, order["id"], key)
    _complete_order(client, token, order["id"], key)

    notifications_after = client.get("/api/v1/notifications").json()
    new_notifications = notifications_after[count_before:]

    assert len(new_notifications) == 2


def test_complete_order_notifications_have_pending_status(client):
    token = _register_and_login(client, _unique_email())
    product = _create_product(client)
    _add_to_cart(client, token, product["product_id"])
    order = _checkout(client, token)

    notifications_before = client.get("/api/v1/notifications").json()
    count_before = len(notifications_before)

    _complete_order(client, token, order["id"], f"status-test-{uuid.uuid4().hex}")

    notifications_after = client.get("/api/v1/notifications").json()
    new_notifications = notifications_after[count_before:]

    for notification in new_notifications:
        assert notification["status"] == "PENDING"
