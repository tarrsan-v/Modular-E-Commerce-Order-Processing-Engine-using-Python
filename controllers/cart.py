from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from controllers.auth import get_current_user
from db.database import get_db
from db.models import CartItemRecord, CartRecord, UserRecord

router = APIRouter(prefix="/api/cart", tags=["cart"])


class AddCartItemRequest(BaseModel):
    product_name: str = Field(min_length=1, max_length=160)
    unit_price: float = Field(gt=0, le=10_000_000)
    gift_wrap: bool = False
    express_shipping: bool = False
    quantity: int = Field(default=1, ge=1, le=100)


def _get_or_create_cart(db: Session, user: UserRecord) -> CartRecord:
    cart = db.scalar(
        select(CartRecord)
        .where(CartRecord.user_id == user.id)
        .options(selectinload(CartRecord.items))
    )
    if cart is None:
        cart = CartRecord(user_id=user.id)
        db.add(cart)
        db.flush()
    return cart


def _cart_payload(cart: CartRecord) -> dict:
    items = []
    subtotal = 0
    for item in cart.items:
        unit_total = item.unit_price_paise
        if item.gift_wrap:
            unit_total += 5000
        if item.express_shipping:
            unit_total += 12000
        line_total = unit_total * item.quantity
        subtotal += line_total
        items.append({
            "id": item.id,
            "product_name": item.product_name,
            "unit_price": item.unit_price_paise / 100,
            "gift_wrap": item.gift_wrap,
            "express_shipping": item.express_shipping,
            "quantity": item.quantity,
            "line_total": line_total / 100,
        })
    return {"items": items, "subtotal": subtotal / 100, "currency": "INR"}


@router.get("")
def get_cart(
    user: Annotated[UserRecord, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    cart = _get_or_create_cart(db, user)
    db.commit()
    return _cart_payload(cart)


@router.post("/items", status_code=status.HTTP_201_CREATED)
def add_cart_item(
    request: AddCartItemRequest,
    user: Annotated[UserRecord, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    cart = _get_or_create_cart(db, user)
    item = CartItemRecord(
        cart_id=cart.id,
        product_name=request.product_name.strip(),
        unit_price_paise=round(request.unit_price * 100),
        gift_wrap=request.gift_wrap,
        express_shipping=request.express_shipping,
        quantity=request.quantity,
    )
    db.add(item)
    db.commit()
    cart = db.scalar(
        select(CartRecord)
        .where(CartRecord.user_id == user.id)
        .options(selectinload(CartRecord.items))
    )
    return _cart_payload(cart)


@router.delete("/items/{item_id}", status_code=status.HTTP_200_OK)
def remove_cart_item(
    item_id: int,
    user: Annotated[UserRecord, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    cart = db.scalar(
        select(CartRecord)
        .where(CartRecord.user_id == user.id)
        .options(selectinload(CartRecord.items))
    )
    item = next((entry for entry in cart.items if entry.id == item_id), None) if cart else None
    if item is None:
        raise HTTPException(status_code=404, detail="Cart item not found")
    db.delete(item)
    db.commit()
    cart = db.scalar(
        select(CartRecord)
        .where(CartRecord.user_id == user.id)
        .options(selectinload(CartRecord.items))
    )
    return _cart_payload(cart)
