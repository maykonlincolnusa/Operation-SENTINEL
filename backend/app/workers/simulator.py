import asyncio
import logging
import random

from app.db.session import AsyncSessionLocal
from app.schemas.events import EventCreate
from app.services.event_service import EventService

logger = logging.getLogger(__name__)


EVENT_TEMPLATES = [
    {
        "source": "gateway",
        "event_type": "latency",
        "service": "edge-api",
        "message": "p95 latency exceeded threshold",
        "payload": {"latency_ms": 1800, "region": "us-east-1"},
    },
    {
        "source": "payments-worker",
        "event_type": "queue_lag",
        "service": "payments",
        "message": "payment settlement queue lag is increasing",
        "payload": {"queue_lag": 12000, "partition": 4},
    },
    {
        "source": "inventory-cron",
        "event_type": "resource",
        "service": "inventory",
        "message": "worker memory pressure warning",
        "payload": {"memory": 82, "cpu": 67},
    },
    {
        "source": "auth-api",
        "event_type": "error_rate",
        "service": "identity",
        "message": "failed healthcheck and elevated error rate",
        "payload": {"error_rate": 0.27, "failed_requests": 780},
    },
    {
        "source": "orders-api",
        "event_type": "request",
        "service": "orders",
        "message": "normal request batch completed",
        "payload": {"latency_ms": 220, "requests": 1200},
    },
]


async def run_simulator(service: EventService, interval_seconds: float) -> None:
    logger.info("event simulator started")
    while True:
        template = random.choice(EVENT_TEMPLATES)
        payload = dict(template["payload"])
        if "latency_ms" in payload:
            payload["latency_ms"] = max(80, int(random.gauss(payload["latency_ms"], 250)))
        if "queue_lag" in payload:
            payload["queue_lag"] = max(100, int(random.gauss(payload["queue_lag"], 2000)))
        event = EventCreate(
            source=template["source"],
            event_type=template["event_type"],
            service=template["service"],
            environment="production",
            message=template["message"],
            payload=payload,
        )
        async with AsyncSessionLocal() as db:
            try:
                await service.ingest(db, event)
            except Exception:
                logger.exception("simulator failed to ingest event")
        await asyncio.sleep(interval_seconds)
