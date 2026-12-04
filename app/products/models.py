from datetime import datetime
from sqlalchemy import (Boolean, String, DateTime, Text, Numeric, Integer,
                        ForeignKey, CheckConstraint, Index, func)
from decimal import Decimal
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.categories.models import CategoryModel
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.shops.models import ShopModel

class ProductModel(Base):
    __tablename__ = "products"
    __table_args__ = (
        CheckConstraint("price >= 0", name="ck_products_price_non_negative"),
        CheckConstraint("stock >= 0", name="ck_products_stock_non_negative"),
        Index("ix_products_category_id", "category_id"),
    )
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        ) 
    shop_id: Mapped[int | None] = mapped_column(
        ForeignKey("shops.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(12,2))
    stock: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    category: Mapped["CategoryModel | None"] = relationship(
        "CategoryModel",
        back_populates="products",
    )

    shop: Mapped["ShopModel | None"] = relationship(
        "ShopModel",
        back_populates="products",
    )   