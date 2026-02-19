from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Sale(Base):
    __tablename__ = "sales"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    nm_id: Mapped[int] = mapped_column(BigInteger, index=True)
    sale_id: Mapped[str] = mapped_column(String(50), unique=True)

    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    quantity: Mapped[int] = mapped_column(default=0)
    finished_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)  # цена продажи
    for_pay: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)  # выплата от WB

    supplier_article: Mapped[str | None] = mapped_column(String(100))
    warehouse_name: Mapped[str | None] = mapped_column(String(200), index=True)
    oblast_okrug_name: Mapped[str | None] = mapped_column(String(200))
    region_name: Mapped[str | None] = mapped_column(String(200))
    subject: Mapped[str | None] = mapped_column(String(200))
    category: Mapped[str | None] = mapped_column(String(200))

    synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="sales")

    __table_args__ = (
        Index("ix_sales_user_date", "user_id", "date"),
        Index("ix_sales_user_nm_date", "user_id", "nm_id", "date"),
    )
