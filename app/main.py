from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import init_db
from app.routers import auth, claims, fraud, settlements


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="ClaimSense",
    description="AI-Powered Insurance Claims Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(claims.router)
app.include_router(fraud.router)
app.include_router(settlements.router)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "ClaimSense"}
