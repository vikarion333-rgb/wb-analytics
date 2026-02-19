from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.services.analytics import AnalyticsService

router = APIRouter(prefix="/warehouses", tags=["warehouses"])


@router.get("")
async def list_warehouses(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    service = AnalyticsService(db, user.id)
    return await service.get_warehouse_analytics()
