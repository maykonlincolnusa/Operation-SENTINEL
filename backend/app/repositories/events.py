from datetime import datetime

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Event
from app.schemas.events import EventCreate


class EventRepository:
    async def create(
        self,
        db: AsyncSession,
        payload: EventCreate,
        severity: str,
        classification: str,
        confidence: float,
    ) -> Event:
        event = Event(
            source=payload.source,
            event_type=payload.event_type,
            service=payload.service,
            environment=payload.environment,
            message=payload.message,
            payload=payload.payload,
            severity=severity,
            classification=classification,
            confidence=confidence,
        )
        db.add(event)
        await db.flush()
        return event

    async def list_recent(self, db: AsyncSession, limit: int = 50) -> list[Event]:
        result = await db.execute(
            select(Event)
            .order_by(Event.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars())

    async def total_count(self, db: AsyncSession) -> int:
        result = await db.execute(select(func.count()).select_from(Event))
        return int(result.scalar_one())

    async def count_since(self, db: AsyncSession, since: datetime) -> int:
        result = await db.execute(select(func.count()).select_from(Event).where(Event.created_at >= since))
        return int(result.scalar_one())

    async def count_by_severity(self, db: AsyncSession, since: datetime | None = None) -> dict[str, int]:
        stmt: Select[tuple[str, int]] = select(Event.severity, func.count()).group_by(Event.severity)
        if since is not None:
            stmt = stmt.where(Event.created_at >= since)
        result = await db.execute(stmt)
        return {severity: int(count) for severity, count in result.all()}
