from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.database import Base


class UserRecord(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120))
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="customer")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    cart: Mapped["CartRecord | None"] = relationship(
        back_populates="user", cascade="all, delete-orphan", uselist=False
    )


class CartRecord(Base):
    __tablename__ = "carts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, index=True)
    user: Mapped[UserRecord] = relationship(back_populates="cart")
    items: Mapped[list["CartItemRecord"]] = relationship(
        back_populates="cart", cascade="all, delete-orphan"
    )


class CartItemRecord(Base):
    __tablename__ = "cart_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    cart_id: Mapped[int] = mapped_column(ForeignKey("carts.id"), index=True)
    product_name: Mapped[str] = mapped_column(String(160))
    unit_price_paise: Mapped[int] = mapped_column(Integer)
    gift_wrap: Mapped[bool] = mapped_column(default=False)
    express_shipping: Mapped[bool] = mapped_column(default=False)
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    cart: Mapped[CartRecord] = relationship(back_populates="items")
