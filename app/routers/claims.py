import uuid
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.claim import Claim
from app.models.user import User
from app.schemas.claim import ClaimCreate, ClaimOut, ClaimStatusUpdate
from app.core.dependencies import get_current_user, require_adjuster

router = APIRouter(prefix="/api/v1/claims", tags=["claims"])

SLA_DAYS = {"LOW": 30, "MEDIUM": 15, "HIGH": 7, "CATASTROPHIC": 3}


def _classify_severity(claim_amount: float, injury: bool, prior: int) -> str:
    if claim_amount > 500000 or (injury and claim_amount > 100000):
        return "CATASTROPHIC"
    if claim_amount > 100000 or (injury and prior >= 2):
        return "HIGH"
    if claim_amount > 25000:
        return "MEDIUM"
    return "LOW"


@router.post("", response_model=ClaimOut, status_code=201)
async def submit_claim(
    data: ClaimCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    severity = _classify_severity(data.claim_amount, data.injury_involved, data.prior_claims_count)
    sla_days = SLA_DAYS[severity]
    claim_number = f"CLM-{uuid.uuid4().hex[:8].upper()}"

    claim = Claim(
        claim_number=claim_number,
        claim_type=data.claim_type,
        severity=severity,
        claimant_name=data.claimant_name,
        claimant_email=data.claimant_email,
        policy_number=data.policy_number,
        claim_amount=data.claim_amount,
        policy_limit=data.policy_limit,
        incident_date=data.incident_date,
        description=data.description,
        injury_involved=data.injury_involved,
        prior_claims_count=data.prior_claims_count,
        sla_deadline=datetime.utcnow() + timedelta(days=sla_days),
    )
    db.add(claim)
    await db.commit()
    await db.refresh(claim)
    return claim


@router.get("", response_model=list[ClaimOut])
async def list_claims(
    status: str = None,
    claim_type: str = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = select(Claim)
    if status:
        query = query.where(Claim.status == status)
    if claim_type:
        query = query.where(Claim.claim_type == claim_type)
    result = await db.execute(query.order_by(Claim.created_at.desc()))
    return result.scalars().all()


@router.get("/sla-alerts", response_model=list[ClaimOut])
async def sla_alerts(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    threshold = datetime.utcnow() + timedelta(days=3)
    result = await db.execute(
        select(Claim)
        .where(Claim.sla_deadline <= threshold)
        .where(Claim.status.notin_(["SETTLED", "CLOSED", "DENIED"]))
    )
    return result.scalars().all()


@router.get("/{claim_id}", response_model=ClaimOut)
async def get_claim(
    claim_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Claim).where(Claim.id == claim_id))
    claim = result.scalar_one_or_none()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claim


@router.put("/{claim_id}/status", response_model=ClaimOut)
async def update_status(
    claim_id: str,
    data: ClaimStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_adjuster),
):
    result = await db.execute(select(Claim).where(Claim.id == claim_id))
    claim = result.scalar_one_or_none()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    claim.status = data.status
    await db.commit()
    await db.refresh(claim)
    return claim
