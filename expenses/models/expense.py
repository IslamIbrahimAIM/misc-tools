from __future__ import annotations
import uuid
from datetime import datetime, UTC
from decimal import Decimal

from sqlalchemy import DateTime, String, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.types import Uuid
from expenses.models.base import Base

class Expense(Base):
    __tablename__ = "expenses"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column( String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False)
    category_id: Mapped[uuid.UUID] = mapped_column( ForeignKey("categories.id"))
    category: Mapped["Category"] = relationship( back_populates="expenses")
    description: Mapped[str] = mapped_column( String(255), nullable=False)
    amount: Mapped[Decimal] = mapped_column( Numeric(10, 2), nullable=False)
