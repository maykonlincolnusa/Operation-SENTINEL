from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.metrics import ALERTS_CREATED, EVENTS_RECEIVED
from app.db.models import Alert, Event
from app.repositories.alerts import AlertRepository
from app.repositories.events import EventRepository
from app.schemas.events import EventCreate
from app.services.ai_classifier import PlaceholderAIClassifier
from app.services.stream import StreamPublisher


@dataclass(frozen=True)
class IngestedEvent:
    event: Event
    alert: Alert | None


class EventService:
    def __init__(
        self,
        settings: Settings,
        classifier: PlaceholderAIClassifier,
        stream: StreamPublisher,
        events: EventRepository | None = None,
        alerts: AlertRepository | None = None,
    ) -> None:
        self.settings = settings
        self.classifier = classifier
        self.stream = stream
        self.events = events or EventRepository()
        self.alerts = alerts or AlertRepository()

    async def ingest(self, db: AsyncSession, payload: EventCreate) -> IngestedEvent:
        classification = await self.classifier.classify(payload)
        event = await self.events.create(
            db=db,
            payload=payload,
            severity=classification.severity,
            classification=classification.label,
            confidence=classification.confidence,
        )

        alert = None
        if classification.severity in self.settings.alert_severity_set:
            alert = await self.alerts.create_for_event(db, event)

        await db.commit()
        await db.refresh(event)
        if alert is not None:
            await db.refresh(alert)

        EVENTS_RECEIVED.labels(severity=event.severity, service=event.service).inc()
        if alert is not None:
            ALERTS_CREATED.labels(severity=alert.severity, service=event.service).inc()

        await self.stream.publish({"type": "event", "payload": self._event_payload(event)})
        if alert is not None:
            await self.stream.publish({"type": "alert", "payload": self._alert_payload(alert)})

        return IngestedEvent(event=event, alert=alert)

    def _event_payload(self, event: Event) -> dict:
        return {
            "id": str(event.id),
            "source": event.source,
            "event_type": event.event_type,
            "service": event.service,
            "environment": event.environment,
            "message": event.message,
            "payload": event.payload,
            "severity": event.severity,
            "classification": event.classification,
            "confidence": event.confidence,
            "created_at": event.created_at.isoformat(),
        }

    def _alert_payload(self, alert: Alert) -> dict:
        return {
            "id": str(alert.id),
            "event_id": str(alert.event_id),
            "title": alert.title,
            "description": alert.description,
            "severity": alert.severity,
            "status": alert.status,
            "created_at": alert.created_at.isoformat(),
            "acknowledged_at": alert.acknowledged_at.isoformat() if alert.acknowledged_at else None,
        }
