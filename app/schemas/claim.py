from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ClaimCreate(BaseModel):
    claim_type: str
    claimant_name: str
    claimant_email: str
    policy_number: str
    claim_amount: float
    policy_limit: float
    incident_date: datetime
    description: str
    injury_involved: bool = False
    prior_claims_count: int = 0


class ClaimStatusUpdate(BaseModel):
    status: str


class ClaimOut(BaseModel):
    id: str
    claim_number: str
    claim_type: str
    severity: str
    status: str
    claimant_name: str
    policy_number: str
    claim_amount: float
    incident_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class FraudScoreOut(BaseModel):
    id: str
    claim_id: str
    score: float
    tier: str
    gb_score: float
    autoencoder_score: float
    risk_factors: str
    scored_at: datetime

    class Config:
        from_attributes = True


class SettlementOut(BaseModel):
    id: str
    claim_id: str
    recommended_low: float
    recommended_high: float
    recommended_amount: float
    rationale: str
    ai_narrative: Optional[str]
    generated_at: datetime

    class Config:
        from_attributes = True
