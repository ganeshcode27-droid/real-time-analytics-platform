import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.db import create_db_and_tables
from app.routers import alerts, auth, dashboards, ingestion, realtime, reports

settings = get_settings()
logger = structlog.get_logger()

app = FastAPI(title=settings.app_name, version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_exception_handlers(app)

app.include_router(auth.router)
app.include_router(ingestion.router)
app.include_router(dashboards.router)
app.include_router(alerts.router)
app.include_router(reports.router)
app.include_router(realtime.router)


@app.on_event("startup")
async def startup() -> None:
    await create_db_and_tables()
    logger.info("application_started", environment=settings.environment)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}
