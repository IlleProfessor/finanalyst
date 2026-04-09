import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.models.watchlist import Watchlist, WatchlistSymbol
from app.schemas.watchlist import WatchlistCreate, WatchlistSymbolAdd, WatchlistOut
from app.api.deps import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=list[WatchlistOut])
async def list_watchlists(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Watchlist)
        .options(selectinload(Watchlist.symbols))
        .where(Watchlist.user_id == current_user.id)
    )
    return result.scalars().all()


@router.post("/", response_model=WatchlistOut, status_code=status.HTTP_201_CREATED)
async def create_watchlist(
    body: WatchlistCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    wl = Watchlist(user_id=current_user.id, name=body.name)
    db.add(wl)
    await db.commit()
    await db.refresh(wl)
    wl.symbols = []
    return wl


@router.delete("/{watchlist_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_watchlist(
    watchlist_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Watchlist).where(Watchlist.id == watchlist_id, Watchlist.user_id == current_user.id))
    wl = result.scalar_one_or_none()
    if not wl:
        raise HTTPException(status_code=404, detail="Watchlist not found")
    await db.delete(wl)
    await db.commit()


@router.post("/{watchlist_id}/symbols", response_model=WatchlistOut, status_code=status.HTTP_201_CREATED)
async def add_symbol(
    watchlist_id: uuid.UUID,
    body: WatchlistSymbolAdd,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Watchlist).options(selectinload(Watchlist.symbols)).where(Watchlist.id == watchlist_id, Watchlist.user_id == current_user.id)
    )
    wl = result.scalar_one_or_none()
    if not wl:
        raise HTTPException(status_code=404, detail="Watchlist not found")

    wl.symbols.append(WatchlistSymbol(watchlist_id=watchlist_id, symbol=body.symbol.upper()))
    await db.commit()
    await db.refresh(wl)
    return wl


@router.delete("/{watchlist_id}/symbols/{symbol}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_symbol(
    watchlist_id: uuid.UUID,
    symbol: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Watchlist).where(Watchlist.id == watchlist_id, Watchlist.user_id == current_user.id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Watchlist not found")

    sym_result = await db.execute(
        select(WatchlistSymbol).where(WatchlistSymbol.watchlist_id == watchlist_id, WatchlistSymbol.symbol == symbol.upper())
    )
    ws = sym_result.scalar_one_or_none()
    if ws:
        await db.delete(ws)
        await db.commit()
