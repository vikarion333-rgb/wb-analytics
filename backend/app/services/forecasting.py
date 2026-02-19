"""Расчёт потребности поставки товаров."""

from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Sale, Stock
from app.models.product import Product


SAFETY_STOCK_DAYS = 14  # страховой запас
FORECAST_DAYS = 30      # горизонт планирования


class ForecastingService:
    def __init__(self, db: AsyncSession, user_id: int):
        self.db = db
        self.user_id = user_id

    async def get_supply_plan(self) -> list[dict]:
        """Расчёт плана поставок для всех товаров."""
        date_from = date.today() - timedelta(days=30)

        # Продажи за 30 дней
        sales_result = await self.db.execute(
            select(
                Sale.nm_id,
                func.sum(Sale.quantity).label("total_qty"),
            )
            .where(
                Sale.user_id == self.user_id,
                Sale.date >= date_from,
                Sale.quantity > 0,
            )
            .group_by(Sale.nm_id)
        )
        sales_map = {r.nm_id: r.total_qty or 0 for r in sales_result}

        # Текущие остатки (сумма по всем складам)
        stocks_result = await self.db.execute(
            select(
                Stock.nm_id,
                func.sum(Stock.quantity).label("total_stock"),
            )
            .where(Stock.user_id == self.user_id)
            .group_by(Stock.nm_id)
        )
        stocks_map = {r.nm_id: r.total_stock or 0 for r in stocks_result}

        # Данные товаров
        products_result = await self.db.execute(
            select(Product).where(Product.user_id == self.user_id)
        )
        products = list(products_result.scalars())

        plan = []
        for product in products:
            nm_id = product.nm_id
            total_sales_30d = sales_map.get(nm_id, 0)
            current_stock = stocks_map.get(nm_id, 0)
            lead_time = product.lead_time_days or 14

            avg_daily_sales = total_sales_30d / 30
            days_of_stock = current_stock / avg_daily_sales if avg_daily_sales > 0 else 999

            # Нужно заказать до этой даты
            order_deadline = date.today() + timedelta(days=max(0, days_of_stock - lead_time - SAFETY_STOCK_DAYS))
            need_order_now = days_of_stock < (lead_time + SAFETY_STOCK_DAYS)

            # Количество для заказа
            target_stock = avg_daily_sales * (FORECAST_DAYS + SAFETY_STOCK_DAYS)
            qty_to_order = max(0, round(target_stock - current_stock))

            plan.append({
                "nm_id": nm_id,
                "name": product.name,
                "supplier_article": product.supplier_article,
                "category": product.category,
                "current_stock": current_stock,
                "avg_daily_sales": round(avg_daily_sales, 2),
                "total_sales_30d": total_sales_30d,
                "days_of_stock": round(days_of_stock, 1) if days_of_stock < 999 else None,
                "lead_time_days": lead_time,
                "qty_to_order": qty_to_order,
                "order_deadline": order_deadline.isoformat() if need_order_now else None,
                "need_order_now": need_order_now,
                "status": self._supply_status(days_of_stock, lead_time),
            })

        # Сортируем: сначала критичные
        plan.sort(key=lambda x: (not x["need_order_now"], x["days_of_stock"] or 999))
        return plan

    def _supply_status(self, days_of_stock: float, lead_time: int) -> str:
        if days_of_stock < lead_time:
            return "critical"   # уже опоздали
        if days_of_stock < lead_time + SAFETY_STOCK_DAYS:
            return "urgent"     # надо заказывать сейчас
        if days_of_stock < lead_time + SAFETY_STOCK_DAYS + 7:
            return "soon"       # скоро надо заказывать
        return "ok"
