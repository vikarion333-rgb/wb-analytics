from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.redis import cache_get, cache_set
from app.models.user import User
from app.services.analytics import AnalyticsService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("")
async def get_dashboard(
    date_from: date = Query(default=None),
    date_to: date = Query(default=None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not date_to:
        date_to = date.today()
    if not date_from:
        date_from = date_to - timedelta(days=30)

    cache_key = f"dashboard:{user.id}:{date_from}:{date_to}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    service = AnalyticsService(db, user.id)
    kpi = await service.get_dashboard(date_from, date_to)
    chart = await service.get_sales_by_day(date_from, date_to)

    result = {"kpi": kpi, "chart": chart, "period": {"from": str(date_from), "to": str(date_to)}}
    await cache_set(cache_key, result, ttl=900)
    return result
