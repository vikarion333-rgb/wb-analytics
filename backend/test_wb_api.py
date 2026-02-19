# -*- coding: utf-8 -*-
"""Быстрый тест WB API ключа без базы данных."""
import asyncio
import sys
from datetime import date, timedelta
import httpx

# Фикс для Windows консоли
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

import os
API_KEY = os.environ.get("WB_API_KEY", "")
if not API_KEY:
    print("Укажите WB_API_KEY в переменных окружения или в .env файле")
    print("Пример: set WB_API_KEY=ваш_ключ && python test_wb_api.py")
    exit(1)

BASE = "https://statistics-api.wildberries.ru"
HEADERS = {"Authorization": API_KEY}


async def test():
    date_from = (date.today() - timedelta(days=30)).isoformat()

    async with httpx.AsyncClient(timeout=30) as client:
        print("=== ТЕСТ WB API ===\n")

        # Тест 1: Продажи
        print("[1] Запрашиваем продажи за последние 30 дней...")
        r = await client.get(
            f"{BASE}/api/v1/supplier/sales",
            headers=HEADERS,
            params={"dateFrom": date_from, "flag": 1},
        )
        print(f"    Статус: {r.status_code}")
        if r.status_code == 200:
            sales = r.json()
            print(f"    OK - Продажи: {len(sales)} записей")
            if sales:
                s = sales[0]
                print(f"    Пример: nmId={s.get('nmId')}, "
                      f"артикул={s.get('supplierArticle')}, "
                      f"сумма={s.get('finishedPrice')} руб, "
                      f"выплата={s.get('forPay')} руб")
                total_revenue = sum(float(x.get("finishedPrice") or 0) for x in sales)
                total_for_pay = sum(float(x.get("forPay") or 0) for x in sales)
                print(f"    Итого выручка: {total_revenue:,.0f} руб")
                print(f"    Итого выплаты: {total_for_pay:,.0f} руб")
                print(f"    Комиссия WB:   {total_revenue - total_for_pay:,.0f} руб "
                      f"({(total_revenue - total_for_pay) / total_revenue * 100:.1f}%)")
        elif r.status_code == 429:
            print("    ЛИМИТ ЗАПРОСОВ - подождите минуту и запустите снова")
        else:
            print(f"    ОШИБКА: {r.text[:200]}")

        print()

        # Тест 2: Остатки
        print("[2] Запрашиваем остатки на складах...")
        r = await client.get(
            f"{BASE}/api/v1/supplier/stocks",
            headers=HEADERS,
            params={"dateFrom": date_from},
        )
        print(f"    Статус: {r.status_code}")
        if r.status_code == 200:
            stocks = r.json()
            print(f"    OK - Остатки: {len(stocks)} позиций")
            if stocks:
                warehouses = {}
                for item in stocks:
                    wh = item.get("warehouseName", "Неизвестно")
                    qty = item.get("quantity", 0)
                    warehouses[wh] = warehouses.get(wh, 0) + qty

                top = sorted(warehouses.items(), key=lambda x: -x[1])[:5]
                print("    ТОП-5 складов по остаткам:")
                for wh, qty in top:
                    print(f"      - {wh}: {qty} шт")

                total_stock = sum(warehouses.values())
                print(f"    Итого на складах: {total_stock} шт")
        elif r.status_code == 429:
            print("    ЛИМИТ ЗАПРОСОВ")
        else:
            print(f"    ОШИБКА: {r.text[:200]}")

        print()
        print("=== ТЕСТ ЗАВЕРШЁН ===")


asyncio.run(test())
