from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event

from app.main import app
from app.REST.data.database import engine, get_db, SessionLocal
from app.REST.data.product_repository import create_tables


@pytest.fixture(scope="session", autouse=True)
def _ensure_orm_tables():
    """TestClient nie zawsze uruchamia lifespan — tworzymy tabele ORM przed testami."""
    create_tables()
    yield


@pytest.fixture(scope="function")
def db_session():
    connection = engine.connect()
    outer_transaction = connection.begin()
    session = SessionLocal(bind=connection)
    nested_transaction = connection.begin_nested()

    @event.listens_for(session, "after_transaction_end")
    def restart_savepoint(sess, transaction):
        nonlocal nested_transaction

        if not nested_transaction.is_active:
            nested_transaction = connection.begin_nested()

    try:
        yield session

    finally:
        session.close()
        outer_transaction.rollback()
        connection.close()


@pytest.fixture(autouse=True)
def mock_delivery():
    """
    Mockuje wysyłkę EMAIL i PUSH — testy nie łączą się z MailHog ani ntfy.
    """
    with (
        patch("app.notifications.service.notification_delivery_service.send_email_notification"),
        patch("app.notifications.service.notification_delivery_service.send_push_notification"),
    ):
        yield


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
