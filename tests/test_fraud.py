import pytest
from datetime import datetime
from unittest.mock import MagicMock
from app.services.fraud_detection_service import _gradient_boosting_score, _classify_tier


def make_claim(amount=10000, limit=50000, prior=0, injury=False, lag_days=2):
    claim = MagicMock()
    claim.claim_amount = amount
    claim.policy_limit = limit
    claim.prior_claims_count = prior
    claim.injury_involved = injury
    claim.report_date = datetime(2024, 6, 15)
    claim.incident_date = datetime(2024, 6, 15 - lag_days)
    claim.id = "test-claim-001"
    return claim


def test_clean_claim():
    claim = make_claim(amount=5000, limit=50000)
    score, factors = _gradient_boosting_score(claim)
    assert score < 25
    assert _classify_tier(score) == "CLEAN"


def test_high_risk_claim():
    claim = make_claim(amount=48000, limit=50000, prior=3, injury=True, lag_days=45)
    score, factors = _gradient_boosting_score(claim)
    assert score >= 50
    assert len(factors) > 0


def test_tier_classification():
    assert _classify_tier(10) == "CLEAN"
    assert _classify_tier(35) == "REVIEW"
    assert _classify_tier(60) == "SUSPICIOUS"
    assert _classify_tier(80) == "HIGH_RISK"
