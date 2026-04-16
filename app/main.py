from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.REST.data.product_repository import create_tables
from app.REST.web.routes import router as products_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="ZTP – produkty",
    lifespan=lifespan,
)

app.include_router(products_router, prefix="/api/v1")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8080, reload=True)
