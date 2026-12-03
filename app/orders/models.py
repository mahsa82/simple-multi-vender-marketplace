from datetime import datetime
from sqlalchemy import (Boolean, String, DateTime, Text, Numeric, Integer,
                        ForeignKey, CheckConstraint, Index, Enum, func)
from decimal import Decimal
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
import enum


class OrderStatus(str, enum.Enum):
    pending = "pending"
    paid = "paid"
    rejected = "rejected"
    
class OrderModel(Base):
    __tablename__ = "orders"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12,2))
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus, name="order_status"),
        default=OrderStatus.paid,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            server_default=func.now(),
            nullable=False,
        )
    

class OrderItemModel(Base):
    __tablename__ = "orders_items"
        
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(Integer, ForeignKey("orders.id", ondelete="CASCADE"))
    

    