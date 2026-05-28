from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.claim import Claim, FraudScore, Settlement
from app.core.config import settings


SEVERITY_MULTIPLIERS = {
    "LOW": 0.4,
    "MEDIUM": 0.65,
    "HIGH": 0.85,
    "CATASTROPHIC": 0.95,
}

FRAUD_DISCOUNT = {
    "CLEAN": 1.0,
    "REVIEW": 0.9,
    "SUSPICIOUS": 0.75,
    "HIGH_RISK": 0.5,
}


def _compute_settlement_range(claim: Claim, fraud_tier: str) -> tuple[float, float, float]:
    base = claim.claim_amount * SEVERITY_MULTIPLIERS.get(claim.severity, 0.65)
    discount = FRAUD_DISCOUNT.get(fraud_tier, 1.0)
    adjusted = base * discount

    low = round(adjusted * 0.80, 2)
    high = round(adjusted * 1.10, 2)
    recommended = round(adjusted, 2)
    return low, high, recommended


def _build_rationale(claim: Claim, fraud_tier: str, recommended: float) -> str:
    lines = [
        f"Claim type: {claim.claim_type}, Severity: {claim.severity}.",
        f"Claimed amount: ${claim.claim_amount:,.2f} against policy limit of ${claim.policy_limit:,.2f}.",
        f"Fraud risk tier: {fraud_tier}.",
    ]
    if claim.injury_involved:
        lines.append("Injury involvement increases settlement consideration.")
    if claim.prior_claims_count > 0:
        lines.append(f"Claimant has {claim.prior_claims_count} prior claim(s) on record.")
    lines.append(f"Recommended settlement: ${recommended:,.2f}.")
    return " ".join(lines)


async def _generate_ai_narrative(claim: Claim, fraud_tier: str, recommended: float) -> str:
    if not settings.ANTHROPIC_API_KEY:
        return _build_rationale(claim, fraud_tier, recommended)
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        prompt = (
            f"You are a senior insurance claims adjuster. Provide a concise settlement recommendation narrative "
            f"for the following claim:\n\n"
            f"Type: {claim.claim_type}\nSeverity: {claim.severity}\n"
            f"Claimed Amount: ${claim.claim_amount:,.2f}\nPolicy Limit: ${claim.policy_limit:,.2f}\n"
            f"Fraud Risk: {fraud_tier}\nInjury Involved: {claim.injury_involved}\n"
            f"Description: {claim.description}\n\n"
            f"Recommended settlement: ${recommended:,.2f}. "
            f"Write 3-4 sentences explaining the basis for this recommendation, coverage considerations, "
            f"and any conditions. Be professional and factual."
        )
        message = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text
    except Exception:
        return _build_rationale(claim, fraud_tier, recommended)


async def generate_settlement(claim_id: str, db: AsyncSession) -> Settlement:
    result = await db.execute(select(Claim).where(Claim.id == claim_id))
    claim = result.scalar_one_or_none()
    if not claim:
        raise ValueError(f"Claim {claim_id} not found")

    fraud_result = await db.execute(select(FraudScore).where(FraudScore.claim_id == claim_id))
    fraud_score = fraud_result.scalar_one_or_none()
    fraud_tier = fraud_score.tier if fraud_score else "REVIEW"

    low, high, recommended = _compute_settlement_range(claim, fraud_tier)
    rationale = _build_rationale(claim, fraud_tier, recommended)
    ai_narrative = await _generate_ai_narrative(claim, fraud_tier, recommended)

    existing = await db.execute(select(Settlement).where(Settlement.claim_id == claim_id))
    settlement = existing.scalar_one_or_none()

    if settlement:
        settlement.recommended_low = low
        settlement.recommended_high = high
        settlement.recommended_amount = recommended
        settlement.rationale = rationale
        settlement.ai_narrative = ai_narrative
    else:
        settlement = Settlement(
            claim_id=claim_id,
            recommended_low=low,
            recommended_high=high,
            recommended_amount=recommended,
            rationale=rationale,
            ai_narrative=ai_narrative,
        )
        db.add(settlement)

    await db.commit()
    await db.refresh(settlement)
    return settlement
