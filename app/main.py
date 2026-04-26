from contextlib import asynccontextmanager
from threading import Thread

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.docs_ui import get_swagger_ui_html_multi
from app.REST.docs_app import product_docs_app
from app.REST.data.product_repository import create_tables
from app.REST.web.routes import router as products_router
from app.identity.docs_app import identity_docs_app
from app.identity.web.routes import router as identity_router
from app.notifications.docs_app import notifications_docs_app
from app.notifications.service.notification_worker import run_worker
from app.notifications.web.routes import router as notifications_router
from app.cart.docs_app import cart_docs_app
from app.cart.web.routes import router as cart_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_tables()
    thread = Thread(target=run_worker, daemon=True)
    thread.start()
    yield


app = FastAPI(
    title="ZTP – produkty i powiadomienia",
    lifespan=lifespan,
    docs_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/docs", include_in_schema=False)
async def swagger_ui_html():
    return get_swagger_ui_html_multi(
        title=f"{app.title} – Swagger UI",
        swagger_ui_parameters={
            "urls": [
                {"url": "/openapi.json", "name": "Pełne API"},
                {"url": "/product-docs/openapi.json", "name": "Produkty (REST)"},
                {"url": "/notifications-docs/openapi.json", "name": "Powiadomienia"},
                {"url": "/identity-docs/openapi.json", "name": "Identity (auth)"},
                {"url": "/cart-docs/openapi.json", "name": "Koszyk (Cart)"},
            ],
            "urls.primaryName": "Pełne API",
            "validatorUrl": None,
        },
    )

app.include_router(products_router, prefix="/api/v1")
app.include_router(notifications_router, prefix="/api/v1")
app.include_router(identity_router, prefix="/api/v1")
app.include_router(cart_router, prefix="/api/v1")

app.mount("/product-docs", product_docs_app)
app.mount("/notifications-docs", notifications_docs_app)
app.mount("/identity-docs", identity_docs_app)
app.mount("/cart-docs", cart_docs_app)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8080, reload=True)
