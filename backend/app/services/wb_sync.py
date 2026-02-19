"""Сервис синхронизации данных с Wildberries API."""

import logging
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis import cache_delete_pattern
from app.core.security import decrypt_api_key
from app.models import Sale, Stock, Income, FinancialReport, SyncLog, User
from app.models.product import Product
from app.services.wb_client import WBClient, WBApiError

logger = logging.getLogger(__name__)


class WBSyncService:
    def __init__(self, db: AsyncSession, user: User):
        self.db = db
        self.user = user
        api_key = decrypt_api_key(user.wb_api_key_encrypted)
        self.client = WBClient(api_key)

    async def _log_start(self, sync_type: str) -> SyncLog:
        log = SyncLog(user_id=self.user.id, sync_type=sync_type)
        self.db.add(log)
        await self.db.commit()
        await self.db.refresh(log)
        return log

    async def _log_finish(self, log: SyncLog, records: int, error: str | None = None):
        log.finished_at = datetime.now(timezone.utc)
        log.records_synced = records
        log.error_message = error
        await self.db.commit()

    async def sync_sales(self, date_from: date | None = None) -> int:
        if date_from is None:
            date_from = date.today() - timedelta(days=90)

        log = await self._log_start("sales")
        try:
            raw = await self.client.get_sales(date_from, flag=1)
            count = await self._upsert_sales(raw)
            await self._log_finish(log, count)
            await cache_delete_pattern(f"dashboard:{self.user.id}:*")
            logger.info(f"User {self.user.id}: synced {count} sales")
            return count
        except WBApiError as e:
            await self._log_finish(log, 0, str(e))
            raise

    async def _upsert_sales(self, raw: list[dict]) -> int:
        if not raw:
            return 0

        rows = [
            {
                "user_id": self.user.id,
                "nm_id": r.get("nmId", 0),
                "sale_id": r.get("saleID", ""),
                "date": r.get("date"),
                "quantity": r.get("quantity", 0),
                "finished_price": r.get("finishedPrice", 0),
                "for_pay": r.get("forPay", 0),
                "supplier_article": r.get("supplierArticle"),
                "warehouse_name": r.get("warehouseName"),
                "oblast_okrug_name": r.get("oblastOkrugName"),
                "region_name": r.get("regionName"),
                "subject": r.get("subject"),
                "category": r.get("category"),
            }
            for r in raw
            if r.get("saleID")
        ]

        if not rows:
            return 0

        stmt = insert(Sale).values(rows)
        stmt = stmt.on_conflict_do_update(
            index_elements=["sale_id"],
            set_={"for_pay": stmt.excluded.for_pay, "finished_price": stmt.excluded.finished_price},
        )
        await self.db.execute(stmt)
        await self.db.commit()

        # Upsert products from sales data
        await self._upsert_products_from_sales(raw)
        return len(rows)

    async def _upsert_products_from_sales(self, raw: list[dict]):
        """Создаём записи товаров если их ещё нет."""
        seen_nm_ids = {}
        for r in raw:
            nm_id = r.get("nmId")
            if nm_id and nm_id not in seen_nm_ids:
                seen_nm_ids[nm_id] = {
                    "user_id": self.user.id,
                    "nm_id": nm_id,
                    "supplier_article": r.get("supplierArticle"),
                    "name": r.get("subject"),
                    "category": r.get("category"),
                }

        for nm_id, data in seen_nm_ids.items():
            result = await self.db.execute(
                select(Product).where(
                    Product.user_id == self.user.id,
                    Product.nm_id == nm_id,
                )
            )
            if not result.scalar_one_or_none():
                self.db.add(Product(**data))

        await self.db.commit()

    async def sync_stocks(self) -> int:
        log = await self._log_start("stocks")
        try:
            date_from = date.today() - timedelta(days=1)
            raw = await self.client.get_stocks(date_from)
            count = await self._replace_stocks(raw)
            await self._log_finish(log, count)
            await cache_delete_pattern(f"supply:{self.user.id}:*")
            return count
        except WBApiError as e:
            await self._log_finish(log, 0, str(e))
            raise

    async def _replace_stocks(self, raw: list[dict]) -> int:
        """Остатки всегда заменяем полностью — это текущий снимок."""
        await self.db.execute(delete(Stock).where(Stock.user_id == self.user.id))

        rows = [
            {
                "user_id": self.user.id,
                "nm_id": r.get("nmId", 0),
                "warehouse_name": r.get("warehouseName", ""),
                "quantity": r.get("quantity", 0),
                "quantity_full": r.get("quantityFull", 0),
                "supplier_article": r.get("supplierArticle"),
                "subject": r.get("subject"),
                "category": r.get("category"),
            }
            for r in raw
        ]

        if rows:
            await self.db.execute(insert(Stock).values(rows))

        await self.db.commit()
        return len(rows)

    async def sync_all(self, date_from: date | None = None) -> dict:
        """Полная синхронизация всех данных."""
        results = {}

        try:
            results["sales"] = await self.sync_sales(date_from)
        except WBApiError as e:
            results["sales_error"] = str(e)

        try:
            results["stocks"] = await self.sync_stocks()
        except WBApiError as e:
            results["stocks_error"] = str(e)

        return results
