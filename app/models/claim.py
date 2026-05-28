import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, Text, Integer, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Claim(Base):
    __tablename__ = "claims"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    claim_number: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    claim_type: Mapped[str] = mapped_column(String, nullable=False)  # AUTO, HEALTH, PROPERTY, LIABILITY, WORKERS_COMP
    severity: Mapped[str] = mapped_column(String, default="MEDIUM")  # LOW, MEDIUM, HIGH, CATASTROPHIC
    status: Mapped[str] = mapped_column(String, default="SUBMITTED")  # SUBMITTED, TRIAGED, UNDER_REVIEW, SETTLED, CLOSED, DENIED
    claimant_name: Mapped[str] = mapped_column(String, nullable=False)
    claimant_email: Mapped[str] = mapped_column(String, nullable=False)
    policy_number: Mapped[str] = mapped_column(String, nullable=False)
    claim_amount: Mapped[float] = mapped_column(Float, nullable=False)
    policy_limit: Mapped[float] = mapped_column(Float, nullable=False)
    incident_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    report_date: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    description: Mapped[str] = mapped_column(Text, nullable=False)
    injury_involved: Mapped[bool] = mapped_column(default=False)
    prior_claims_count: Mapped[int] = mapped_column(Integer, default=0)
    assigned_adjuster_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=True)
    sla_deadline: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    fraud_score: Mapped["FraudScore"] = relationship("FraudScore", back_populates="claim", uselist=False)
    settlement: Mapped["Settlement"] = relationship("Settlement", back_populates="claim", uselist=False)


class FraudScore(Base):
    __tablename__ = "fraud_scores"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    claim_id: Mapped[str] = mapped_column(String, ForeignKey("claims.id"), unique=True)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    tier: Mapped[str] = mapped_column(String, nullable=False)  # CLEAN, REVIEW, SUSPICIOUS, HIGH_RISK
    gb_score: Mapped[float] = mapped_column(Float)
    autoencoder_score: Mapped[float] = mapped_column(Float)
    risk_factors: Mapped[str] = mapped_column(Text)
    scored_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    claim: Mapped["Claim"] = relationship("Claim", back_populates="fraud_score")


class Settlement(Base):
    __tablename__ = "settlements"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    claim_id: Mapped[str] = mapped_column(String, ForeignKey("claims.id"), unique=True)
    recommended_low: Mapped[float] = mapped_column(Float)
    recommended_high: Mapped[float] = mapped_column(Float)
    recommended_amount: Mapped[float] = mapped_column(Float)
    rationale: Mapped[str] = mapped_column(Text)
    ai_narrative: Mapped[str] = mapped_column(Text, nullable=True)
    generated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    claim: Mapped["Claim"] = relationship("Claim", back_populates="settlement")
