from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class FinancialReport(Base):
    """Детальный финансовый отчёт от WB — /reportDetailByPeriod"""

    __tablename__ = "financial_reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    nm_id: Mapped[int | None] = mapped_column(BigInteger, index=True)
    rr_dt: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # дата операции

    subject_name: Mapped[str | None] = mapped_column(String(300))
    supplier_oper_name: Mapped[str | None] = mapped_column(String(300))  # тип операции
    supplier_article: Mapped[str | None] = mapped_column(String(100))

    quantity: Mapped[int] = mapped_column(default=0)
    retail_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    retail_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    commission_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0)

    # Ключевые финансовые статьи
    delivery_rub: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)  # логистика
    storage_fee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)  # хранение
    penalty: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)  # штрафы
    additional_payment: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    ppvz_for_pay: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)  # выплата WB

    date_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    date_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        Index("ix_financial_user_nm_date", "user_id", "nm_id", "rr_dt"),
    )
