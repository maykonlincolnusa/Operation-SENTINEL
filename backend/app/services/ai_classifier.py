import asyncio
from dataclasses import dataclass
from typing import Any

from app.core.metrics import AI_CLASSIFICATION_SECONDS
from app.schemas.events import EventCreate


@dataclass(frozen=True)
class Classification:
    severity: str
    label: str
    confidence: float


class PlaceholderAIClassifier:
    """Deterministic local classifier that can be replaced by an LLM gateway."""

    async def classify(self, event: EventCreate) -> Classification:
        with AI_CLASSIFICATION_SECONDS.time():
            await asyncio.sleep(0)
            text = f"{event.event_type} {event.service} {event.message}".lower()
            payload = event.payload

            if self._has_any(text, ["outage", "unavailable", "sev1", "data loss", "panic", "failed healthcheck"]):
                return Classification("critical", "service_availability_risk", 0.95)
            if self._numeric(payload, "error_rate") >= 0.2 or self._numeric(payload, "failed_requests") >= 500:
                return Classification("critical", "error_budget_burn", 0.92)
            if self._numeric(payload, "queue_lag") >= 10000:
                return Classification("high", "stream_backlog_risk", 0.9)
            if self._numeric(payload, "latency_ms") >= 1500 or self._has_any(text, ["timeout", "timeouts"]):
                return Classification("high", "latency_degradation", 0.88)
            if self._numeric(payload, "cpu") >= 90 or self._numeric(payload, "memory") >= 90:
                return Classification("high", "resource_saturation", 0.86)
            if self._numeric(payload, "cpu") >= 75 or self._numeric(payload, "memory") >= 75:
                return Classification("medium", "resource_pressure", 0.78)
            if self._has_any(text, ["retry", "retries", "degraded", "warning", "throttle"]):
                return Classification("medium", "operational_warning", 0.75)
            return Classification("low", "normal_operational_event", 0.68)

    def _has_any(self, text: str, terms: list[str]) -> bool:
        return any(term in text for term in terms)

    def _numeric(self, payload: dict[str, Any], key: str) -> float:
        value = payload.get(key)
        if isinstance(value, int | float):
            return float(value)
        return 0.0
