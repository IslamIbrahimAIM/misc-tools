from __future__ import annotations

import uuid
from datetime import datetime, UTC

from sqlalchemy import DateTime, String

from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship
from sqlalchemy.types import Uuid

from expenses.models.base import Base

class Category(Base):
    __tablename__ = "categories"
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column( String(255), unique=True, nullable=False)
    expenses: Mapped[list["Expense"]] = relationship(back_populates="category")
