from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.product import Product
from app.models.user import User
from app.schemas.product import ProductUpdate
from app.services.analytics import AnalyticsService

router = APIRouter(prefix="/products", tags=["products"])


@router.get("")
async def list_products(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    service = AnalyticsService(db, user.id)
    return await service.get_products_economics()


@router.get("/{nm_id}")
async def get_product(
    nm_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Product).where(Product.user_id == user.id, Product.nm_id == nm_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Товар не найден")
    return product


@router.patch("/{nm_id}")
async def update_product(
    nm_id: int,
    body: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Product).where(Product.user_id == user.id, Product.nm_id == nm_id)
    )
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Товар не найден")

    if body.cogs is not None:
        product.cogs = body.cogs
    if body.lead_time_days is not None:
        product.lead_time_days = body.lead_time_days

    await db.commit()
    return {"message": "Обновлено"}
