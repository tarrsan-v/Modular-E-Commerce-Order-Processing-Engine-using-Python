from fastapi import FastAPI

from controllers.auth import router as auth_router
from controllers.cart import router as cart_router
from db.database import Base, engine
from db import models  # noqa: F401 - register ORM models with SQLAlchemy metadata

app = FastAPI(
    title="Modular E-Commerce Order Processing Engine",
    version="0.2.0",
    description="Authenticated e-commerce API with persistent, customer-specific carts.",
)


@app.on_event("startup")
def create_development_tables():
    # Convenient for local development. Use Alembic migrations in production.
    Base.metadata.create_all(bind=engine)


app.include_router(auth_router)
app.include_router(cart_router)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}
