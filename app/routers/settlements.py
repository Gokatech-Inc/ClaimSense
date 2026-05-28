from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.claim import Settlement
from app.models.user import User
from app.schemas.claim import SettlementOut
from app.core.dependencies import get_current_user
from app.services.settlement_service import generate_settlement

router = APIRouter(prefix="/api/v1/settlements", tags=["settlements"])


@router.post("/{claim_id}", response_model=SettlementOut)
async def create_settlement(
    claim_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    try:
        return await generate_settlement(claim_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{claim_id}", response_model=SettlementOut)
async def get_settlement(
    claim_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Settlement).where(Settlement.claim_id == claim_id))
    settlement = result.scalar_one_or_none()
    if not settlement:
        raise HTTPException(status_code=404, detail="No settlement recommendation found")
    return settlement
