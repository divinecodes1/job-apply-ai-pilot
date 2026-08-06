from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    applications,
    audit,
    auth,
    automation,
    candidates,
    discovery,
    documents,
    followups,
    health,
    jobs,
    screening,
)
from app.core.config import get_settings
from app.core.database import Base, engine

settings = get_settings()

# MVP convenience: create tables directly instead of requiring an alembic
# upgrade on first run. Real schema changes still go through migrations
# (see backend/alembic) once the schema stabilizes past Phase 1.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ApplyPilot AI", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(candidates.router)
app.include_router(jobs.router)
app.include_router(applications.router)
app.include_router(documents.router)
app.include_router(audit.router)
app.include_router(discovery.router)
app.include_router(automation.router)
app.include_router(screening.router)
app.include_router(followups.router)
