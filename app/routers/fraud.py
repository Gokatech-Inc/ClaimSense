from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.claim import FraudScore
from app.models.user import User
from app.schemas.claim import FraudScoreOut
from app.core.dependencies import get_current_user
from app.services.fraud_detection_service import run_fraud_detection

router = APIRouter(prefix="/api/v1/fraud", tags=["fraud"])


@router.post("/score/{claim_id}", response_model=FraudScoreOut)
async def score_claim(
    claim_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    try:
        return await run_fraud_detection(claim_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/score/{claim_id}", response_model=FraudScoreOut)
async def get_fraud_score(
    claim_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(FraudScore).where(FraudScore.claim_id == claim_id))
    score = result.scalar_one_or_none()
    if not score:
        raise HTTPException(status_code=404, detail="Fraud score not found. Run detection first.")
    return score
