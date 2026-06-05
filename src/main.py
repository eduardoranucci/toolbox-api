from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from slowapi.errors import RateLimitExceeded
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware

from src.core.config import settings
from src.core.exceptions import rate_limit_exceeded_handler, unhandled_exception_handler
from src.core.limiter import limiter
from src.core.logging import setup_logging
from src.domains.example.router import router as example_router
from src.middleware.correlation_id import CorrelationIdMiddleware

setup_logging(level=settings.log_level)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    yield


app = FastAPI(
    title="FastAPI Template",
    description="Template FastAPI com estrutura por domínio, rate limiting e MySQL async.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)
app.add_middleware(CorrelationIdMiddleware)

app.include_router(example_router, prefix="/api")


@app.get("/health", tags=["Health"], summary="Health check")
async def health_check() -> dict:
    if not settings.enable_database:
        return {"status": "ok", "database": "disabled"}

    db_status = "unavailable"
    try:
        from src.core.database import AsyncSessionLocal
        if AsyncSessionLocal is not None:
            async with AsyncSessionLocal() as session:
                await session.execute(text("SELECT 1"))
                db_status = "ok"
    except Exception:
        pass

    return {"status": "ok", "database": db_status}
