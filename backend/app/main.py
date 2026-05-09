import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.init_db import init_db
from app.routes import alerts, dashboard, events, metrics, stream
from app.services.ai_classifier import PlaceholderAIClassifier
from app.services.event_service import EventService
from app.services.stream import StreamPublisher
from app.workers.simulator import run_simulator

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()

    app.state.classifier = PlaceholderAIClassifier()
    app.state.stream = StreamPublisher(settings.redis_url)
    await app.state.stream.connect()
    app.state.event_service = EventService(settings, app.state.classifier, app.state.stream)

    simulator_task: asyncio.Task | None = None
    if settings.simulator_enabled:
        simulator_task = asyncio.create_task(
            run_simulator(app.state.event_service, settings.simulator_interval_seconds)
        )

    try:
        yield
    finally:
        if simulator_task is not None:
            simulator_task.cancel()
            try:
                await simulator_task
            except asyncio.CancelledError:
                logger.info("event simulator stopped")
        await app.state.stream.close()


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(events.router, prefix="/api")
app.include_router(alerts.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(stream.router, prefix="/api")
app.include_router(metrics.router)


@app.get("/health", tags=["observability"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}
