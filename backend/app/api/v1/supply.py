import io
from datetime import date

import pandas as pd
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.services.forecasting import ForecastingService

router = APIRouter(prefix="/supply-plan", tags=["supply"])


@router.get("")
async def get_supply_plan(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    service = ForecastingService(db, user.id)
    return await service.get_supply_plan()


@router.get("/export")
async def export_supply_plan(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    service = ForecastingService(db, user.id)
    plan = await service.get_supply_plan()

    df = pd.DataFrame([
        {
            "Артикул": item["supplier_article"] or "",
            "Название": item["name"] or "",
            "nmId": item["nm_id"],
            "Остаток": item["current_stock"],
            "Продаж/день": item["avg_daily_sales"],
            "Дней осталось": item["days_of_stock"],
            "Срок поставки (дн)": item["lead_time_days"],
            "Заказать (шт)": item["qty_to_order"],
            "Заказать до": item["order_deadline"] or "",
            "Статус": item["status"],
        }
        for item in plan
    ])

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="План поставок")

    output.seek(0)
    filename = f"supply_plan_{date.today()}.xlsx"
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
