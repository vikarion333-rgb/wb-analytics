from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token
from app.models.user import User

bearer = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    token = credentials.credentials
    data = decode_token(token)

    if not data or "sub" not in data:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Невалидный токен")

    result = await db.execute(select(User).where(User.id == int(data["sub"])))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Пользователь не найден")

    return user


async def get_current_user_with_key(user: User = Depends(get_current_user)) -> User:
    if not user.wb_api_key_encrypted:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "API ключ Wildberries не настроен. Добавьте его в настройках.",
        )
    return user
