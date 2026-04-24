from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.REST.data.product_repository import create_tables
from app.REST.web.routes import router as products_router
from app.identity.web.routes import router as identity_router
from app.notifications.web.routes import router as notifications_router
from app.cart.web.routes import router as cart_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="ZTP – produkty i powiadomienia",
    lifespan=lifespan,
)

app.include_router(products_router, prefix="/api/v1")
app.include_router(identity_router, prefix="/api/v1")
app.include_router(notifications_router, prefix="/api/v1")
app.include_router(cart_router, prefix="/api/v1")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8080, reload=True)
