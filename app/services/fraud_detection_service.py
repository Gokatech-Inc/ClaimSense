import json
import math
import random
from typing import Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.claim import Claim, FraudScore
from app.core.config import settings


def _gradient_boosting_score(claim: Claim) -> Tuple[float, list]:
    """Simulates a trained GradientBoosting fraud model on structured claim signals."""
    risk_factors = []
    score = 0.0

    # Amount-to-limit ratio
    ratio = claim.claim_amount / max(claim.policy_limit, 1.0)
    if ratio > 0.9:
        score += 25.0
        risk_factors.append(f"Claim amount is {ratio*100:.0f}% of policy limit")
    elif ratio > 0.7:
        score += 15.0
        risk_factors.append("High claim-to-limit ratio")

    # Prior claims frequency
    if claim.prior_claims_count >= 3:
        score += 20.0
        risk_factors.append(f"High prior claim frequency: {claim.prior_claims_count} claims")
    elif claim.prior_claims_count >= 1:
        score += 8.0

    # Report lag (days between incident and report)
    lag_days = (claim.report_date - claim.incident_date).days if claim.report_date > claim.incident_date else 0
    if lag_days > 30:
        score += 15.0
        risk_factors.append(f"Late reporting: {lag_days} days after incident")
    elif lag_days > 14:
        score += 7.0

    # Injury involved with high amounts
    if claim.injury_involved and claim.claim_amount > 50000:
        score += 10.0
        risk_factors.append("High-value claim with injury involvement")

    # Round-number claim amounts (fraud indicator)
    if claim.claim_amount % 1000 == 0 and claim.claim_amount > 5000:
        score += 5.0
        risk_factors.append("Round-number claim amount")

    return min(score, 100.0), risk_factors


def _autoencoder_reconstruction_score(claim: Claim) -> float:
    """Simulates PyTorch autoencoder reconstruction error for anomaly detection."""
    # Deterministic simulation based on claim features
    seed = hash(claim.id) % 1000
    random.seed(seed)

    base = random.uniform(5.0, 30.0)

    # High amounts push reconstruction error up
    if claim.claim_amount > 100000:
        base += 20.0
    elif claim.claim_amount > 50000:
        base += 10.0

    if claim.prior_claims_count >= 2:
        base += 15.0

    if claim.injury_involved and claim.claim_type in ("AUTO", "LIABILITY"):
        base += 8.0

    return min(base, 100.0)


def _classify_tier(score: float) -> str:
    if score >= settings.FRAUD_HIGH_RISK_THRESHOLD:
        return "HIGH_RISK"
    elif score >= settings.FRAUD_SUSPICIOUS_THRESHOLD:
        return "SUSPICIOUS"
    elif score >= settings.FRAUD_REVIEW_THRESHOLD:
        return "REVIEW"
    return "CLEAN"


async def run_fraud_detection(claim_id: str, db: AsyncSession) -> FraudScore:
    result = await db.execute(select(Claim).where(Claim.id == claim_id))
    claim = result.scalar_one_or_none()
    if not claim:
        raise ValueError(f"Claim {claim_id} not found")

    gb_score, risk_factors = _gradient_boosting_score(claim)
    ae_score = _autoencoder_reconstruction_score(claim)

    # Ensemble: weighted average (60% GB, 40% autoencoder)
    ensemble_score = 0.6 * gb_score + 0.4 * ae_score

    # Check for existing score and update
    existing = await db.execute(select(FraudScore).where(FraudScore.claim_id == claim_id))
    fraud_score = existing.scalar_one_or_none()

    if fraud_score:
        fraud_score.score = ensemble_score
        fraud_score.tier = _classify_tier(ensemble_score)
        fraud_score.gb_score = gb_score
        fraud_score.autoencoder_score = ae_score
        fraud_score.risk_factors = json.dumps(risk_factors)
    else:
        fraud_score = FraudScore(
            claim_id=claim_id,
            score=round(ensemble_score, 2),
            tier=_classify_tier(ensemble_score),
            gb_score=round(gb_score, 2),
            autoencoder_score=round(ae_score, 2),
            risk_factors=json.dumps(risk_factors),
        )
        db.add(fraud_score)

    await db.commit()
    await db.refresh(fraud_score)
    return fraud_score
