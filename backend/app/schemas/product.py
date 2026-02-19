from decimal import Decimal

from pydantic import BaseModel


class ProductUpdate(BaseModel):
    cogs: Decimal | None = None
    lead_time_days: int | None = None
