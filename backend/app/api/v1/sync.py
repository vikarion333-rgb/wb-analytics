from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user_with_key
from app.core.database import get_db
from app.models.sync_log import SyncLog
from app.models.user import User
from app.services.wb_sync import WBSyncService

router = APIRouter(prefix="/sync", tags=["sync"])


@router.get("/status")
async def sync_status(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user_with_key),
):
    result = await db.execute(
        select(SyncLog)
        .where(SyncLog.user_id == user.id)
        .order_by(desc(SyncLog.started_at))
        .limit(10)
    )
    logs = result.scalars().all()
    return {
        "last_sync": logs[0].finished_at if logs else None,
        "history": [
            {
                "type": log.sync_type,
                "started_at": log.started_at,
                "finished_at": log.finished_at,
                "records": log.records_synced,
                "success": log.is_success,
                "error": log.error_message,
            }
            for log in logs
        ],
    }


@router.post("/trigger")
async def trigger_sync(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user_with_key),
):
    background_tasks.add_task(_run_sync, user.id)
    return {"message": "Синхронизация запущена"}


async def _run_sync(user_id: int):
    from app.core.database import AsyncSessionLocal
    from sqlalchemy import select as sa_select
    async with AsyncSessionLocal() as db:
        result = await db.execute(sa_select(User).where(User.id == user_id))
        user = result.scalar_one()
        service = WBSyncService(db, user)
        await service.sync_all()
