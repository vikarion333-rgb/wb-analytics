"""Клиент для Wildberries Statistics API."""

import logging
from datetime import datetime, date
from typing import Any

import httpx

logger = logging.getLogger(__name__)

WB_STATS_BASE = "https://statistics-api.wildberries.ru"


class WBApiError(Exception):
    def __init__(self, status: int, message: str):
        self.status = status
        self.message = message
        super().__init__(f"WB API error {status}: {message}")


class WBClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {"Authorization": api_key}

    async def _get(self, path: str, params: dict) -> list[dict]:
        url = f"{WB_STATS_BASE}{path}"
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.get(url, headers=self.headers, params=params)

        if resp.status_code == 401:
            raise WBApiError(401, "Неверный API ключ Wildberries")
        if resp.status_code == 429:
            raise WBApiError(429, "Превышен лимит запросов WB API")
        if resp.status_code >= 400:
            raise WBApiError(resp.status_code, resp.text[:200])

        data = resp.json()
        return data if isinstance(data, list) else []

    async def get_sales(self, date_from: date, flag: int = 0) -> list[dict]:
        """Продажи начиная с date_from. flag=0 — только новые, flag=1 — все."""
        return await self._get(
            "/api/v1/supplier/sales",
            {"dateFrom": date_from.isoformat(), "flag": flag},
        )

    async def get_orders(self, date_from: date, flag: int = 0) -> list[dict]:
        """Заказы начиная с date_from."""
        return await self._get(
            "/api/v1/supplier/orders",
            {"dateFrom": date_from.isoformat(), "flag": flag},
        )

    async def get_stocks(self, date_from: date) -> list[dict]:
        """Текущие остатки по складам."""
        return await self._get(
            "/api/v1/supplier/stocks",
            {"dateFrom": date_from.isoformat()},
        )

    async def get_incomes(self, date_from: date) -> list[dict]:
        """Поставки (приёмки) начиная с date_from."""
        return await self._get(
            "/api/v1/supplier/incomes",
            {"dateFrom": date_from.isoformat()},
        )

    async def get_financial_report(
        self, date_from: date, date_to: date, rrdid: int = 0, limit: int = 100_000
    ) -> list[dict]:
        """Детальный финансовый отчёт за период."""
        return await self._get(
            "/api/v1/supplier/reportDetailByPeriod",
            {
                "dateFrom": date_from.isoformat(),
                "dateTo": date_to.isoformat(),
                "rrdid": rrdid,
                "limit": limit,
            },
        )

    async def validate_key(self) -> bool:
        """Проверить что ключ рабочий."""
        try:
            from datetime import timedelta
            yesterday = date.today() - timedelta(days=1)
            await self.get_sales(yesterday)
            return True
        except WBApiError as e:
            if e.status == 401:
                return False
            return True  # другие ошибки — ключ валидный, просто нет данных
