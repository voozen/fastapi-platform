import uuid


def _unique_product_name() -> str:
    return uuid.uuid4().hex[:12]


def _valid_payload(product_name: str) -> dict:
    return {
        "product_name": product_name,
        "category_id": 1,
        "price": 99.99,
        "quantity": 5,
    }


def test_post_products_success(client):
    """POST /api/v1/products — poprawny przykład."""
    name = _unique_product_name()
    payload = _valid_payload(name)

    response = client.post("/api/v1/products", json=payload)

    assert response.status_code == 201
    created = response.json()
    assert created["product_name"] == name
    assert created["price"] == payload["price"]
    assert created["quantity"] == payload["quantity"]
    assert created["category"]["id"] == 1


def test_post_products_validation_error(client):
    """POST /api/v1/products — błąd walidacji (nazwa za krótka)."""
    payload = _valid_payload("ab")
    response = client.post("/api/v1/products", json=payload)
    assert response.status_code == 422


def test_put_products_success(client):
    """PUT /api/v1/products/{id} — poprawna zmiana."""
    name = _unique_product_name()
    create_response = client.post("/api/v1/products", json=_valid_payload(name))
    assert create_response.status_code == 201
    product_id = create_response.json()["product_id"]

    new_name = _unique_product_name()
    put_payload = {
        "product_name": new_name,
        "category_id": 2,
        "price": 55.5,
        "quantity": 20,
    }
    put_response = client.put(f"/api/v1/products/{product_id}", json=put_payload)

    assert put_response.status_code == 200
    updated = put_response.json()
    assert updated["product_name"] == new_name
    assert updated["price"] == put_payload["price"]
    assert updated["category"]["id"] == 2


def test_get_product_history_records_changes(client):
    """GET /api/v1/products/{id}/history — zmiany zapisane w historii (CREATE + REPLACE)."""
    name = _unique_product_name()
    create_response = client.post("/api/v1/products", json=_valid_payload(name))
    assert create_response.status_code == 201
    product_id = create_response.json()["product_id"]

    new_name = _unique_product_name()
    put_payload = {
        "product_name": new_name,
        "category_id": 2,
        "price": 55.5,
        "quantity": 20,
    }
    client.put(f"/api/v1/products/{product_id}", json=put_payload)

    history_response = client.get(f"/api/v1/products/{product_id}/history")
    assert history_response.status_code == 200
    history = history_response.json()

    assert isinstance(history, list)
    assert len(history) >= 2

    create_entry = next(e for e in history if e["action"] == "CREATE")
    assert create_entry["product_id"] == product_id
    assert create_entry["previous_state"] == {}
    assert create_entry["current_state"]["product_name"] == name

    replace_entry = next(e for e in history if e["action"] == "REPLACE")
    assert replace_entry["previous_state"]["product_name"] == name
    assert replace_entry["current_state"]["product_name"] == new_name
    assert replace_entry["previous_state"]["price"] == 99.99
    assert replace_entry["current_state"]["price"] == put_payload["price"]
