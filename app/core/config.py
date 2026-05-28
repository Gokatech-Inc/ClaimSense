from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://claimsense:claimsense@localhost:5432/claimsense"
    REDIS_URL: str = "redis://localhost:6379"
    SECRET_KEY: str = "dev-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ANTHROPIC_API_KEY: str = ""

    FRAUD_HIGH_RISK_THRESHOLD: int = 75
    FRAUD_SUSPICIOUS_THRESHOLD: int = 50
    FRAUD_REVIEW_THRESHOLD: int = 25

    class Config:
        env_file = ".env"


settings = Settings()
