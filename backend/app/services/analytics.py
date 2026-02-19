"""Сервис аналитики: юнит-экономика, дашборд, склады."""

from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Sale, Stock
from app.models.product import Product


class AnalyticsService:
    def __init__(self, db: AsyncSession, user_id: int):
        self.db = db
        self.user_id = user_id

    async def get_dashboard(self, date_from: date, date_to: date) -> dict:
        """KPI для дашборда за период."""
        result = await self.db.execute(
            select(
                func.count(Sale.id).label("orders_count"),
                func.sum(Sale.finished_price).label("revenue"),
                func.sum(Sale.for_pay).label("for_pay"),
                func.sum(Sale.quantity).label("items_sold"),
            ).where(
                Sale.user_id == self.user_id,
                Sale.date >= date_from,
                Sale.date <= date_to,
                Sale.quantity > 0,
            )
        )
        row = result.one()

        revenue = float(row.revenue or 0)
        for_pay = float(row.for_pay or 0)
        orders = row.orders_count or 0

        return {
            "revenue": revenue,
            "for_pay": for_pay,
            "orders_count": orders,
            "items_sold": row.items_sold or 0,
            "avg_order_value": revenue / orders if orders else 0,
            "wb_commission": revenue - for_pay,
            "wb_commission_pct": (revenue - for_pay) / revenue * 100 if revenue else 0,
        }

    async def get_sales_by_day(self, date_from: date, date_to: date) -> list[dict]:
        """Продажи по дням для графика."""
        result = await self.db.execute(
            select(
                func.date(Sale.date).label("day"),
                func.sum(Sale.finished_price).label("revenue"),
                func.sum(Sale.for_pay).label("for_pay"),
                func.count(Sale.id).label("orders"),
            )
            .where(
                Sale.user_id == self.user_id,
                Sale.date >= date_from,
                Sale.date <= date_to,
                Sale.quantity > 0,
            )
            .group_by(func.date(Sale.date))
            .order_by(func.date(Sale.date))
        )
        return [
            {
                "day": str(row.day),
                "revenue": float(row.revenue or 0),
                "for_pay": float(row.for_pay or 0),
                "orders": row.orders,
            }
            for row in result
        ]

    async def get_products_economics(self) -> list[dict]:
        """Юнит-экономика по всем товарам (за последние 30 дней)."""
        date_from = date.today() - timedelta(days=30)

        sales_result = await self.db.execute(
            select(
                Sale.nm_id,
                func.sum(Sale.finished_price).label("revenue"),
                func.sum(Sale.for_pay).label("for_pay"),
                func.count(Sale.id).label("orders"),
                func.sum(Sale.quantity).label("items_sold"),
            )
            .where(
                Sale.user_id == self.user_id,
                Sale.date >= date_from,
                Sale.quantity > 0,
            )
            .group_by(Sale.nm_id)
            .order_by(func.sum(Sale.finished_price).desc())
        )

        products_result = await self.db.execute(
            select(Product).where(Product.user_id == self.user_id)
        )
        products_map = {p.nm_id: p for p in products_result.scalars()}

        economics = []
        for row in sales_result:
            product = products_map.get(row.nm_id)
            revenue = float(row.revenue or 0)
            for_pay = float(row.for_pay or 0)
            cogs = float(product.cogs or 0) if product and product.cogs else None
            items = row.items_sold or 1

            wb_fee = revenue - for_pay
            gross_profit = for_pay - (cogs * items if cogs else 0)
            margin_pct = gross_profit / revenue * 100 if revenue and cogs else None
            roi_pct = gross_profit / (cogs * items) * 100 if cogs and cogs * items else None

            economics.append({
                "nm_id": row.nm_id,
                "name": product.name if product else None,
                "supplier_article": product.supplier_article if product else None,
                "category": product.category if product else None,
                "cogs": cogs,
                "revenue": revenue,
                "for_pay": for_pay,
                "wb_fee": wb_fee,
                "wb_fee_pct": wb_fee / revenue * 100 if revenue else 0,
                "orders": row.orders,
                "items_sold": row.items_sold,
                "avg_price": revenue / items,
                "gross_profit": gross_profit if cogs else None,
                "margin_pct": margin_pct,
                "roi_pct": roi_pct,
                "profitability": self._profitability_label(margin_pct),
            })

        return economics

    def _profitability_label(self, margin_pct: float | None) -> str:
        if margin_pct is None:
            return "unknown"
        if margin_pct >= 20:
            return "good"
        if margin_pct >= 10:
            return "ok"
        return "bad"

    async def get_warehouse_analytics(self) -> list[dict]:
        """Аналитика по складам WB."""
        date_from = date.today() - timedelta(days=30)

        sales_result = await self.db.execute(
            select(
                Sale.warehouse_name,
                func.sum(Sale.finished_price).label("revenue"),
                func.sum(Sale.for_pay).label("for_pay"),
                func.count(Sale.id).label("orders"),
            )
            .where(
                Sale.user_id == self.user_id,
                Sale.date >= date_from,
                Sale.quantity > 0,
                Sale.warehouse_name.isnot(None),
            )
            .group_by(Sale.warehouse_name)
            .order_by(func.sum(Sale.finished_price).desc())
        )

        stocks_result = await self.db.execute(
            select(
                Stock.warehouse_name,
                func.sum(Stock.quantity).label("total_stock"),
            )
            .where(Stock.user_id == self.user_id)
            .group_by(Stock.warehouse_name)
        )
        stocks_map = {r.warehouse_name: r.total_stock for r in stocks_result}

        warehouses = []
        for row in sales_result:
            stock = stocks_map.get(row.warehouse_name, 0)
            revenue = float(row.revenue or 0)
            orders = row.orders or 0
            turnover = orders / stock if stock > 0 else 0

            warehouses.append({
                "warehouse_name": row.warehouse_name,
                "revenue": revenue,
                "for_pay": float(row.for_pay or 0),
                "orders": orders,
                "current_stock": stock,
                "turnover_rate": round(turnover, 3),
                "status": "top" if turnover > 0.1 else ("dead" if turnover < 0.01 else "ok"),
            })

        return warehouses
