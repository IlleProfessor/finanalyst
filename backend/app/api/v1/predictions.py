from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.models.prediction import Prediction
from app.schemas.prediction import PredictionOut
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/{symbol}", response_model=list[PredictionOut])
async def get_predictions(
    symbol: str,
    horizon: str = Query("1d", description="Prediction horizon: 1d or 1w"),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Prediction)
        .where(Prediction.symbol == symbol.upper(), Prediction.horizon == horizon)
        .order_by(Prediction.created_at.desc())
        .limit(limit)
    )
    return result.scalars().all()
