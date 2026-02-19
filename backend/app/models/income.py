from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Income(Base):
    __tablename__ = "incomes"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    nm_id: Mapped[int] = mapped_column(BigInteger, index=True)
    income_id: Mapped[int] = mapped_column(BigInteger)

    quantity: Mapped[int] = mapped_column(default=0)
    total_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    date_close: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)

    supplier_article: Mapped[str | None] = mapped_column(String(100))
    subject: Mapped[str | None] = mapped_column(String(200))
    category: Mapped[str | None] = mapped_column(String(200))
    warehouse_name: Mapped[str | None] = mapped_column(String(200))
    status: Mapped[str | None] = mapped_column(String(50))

    synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
