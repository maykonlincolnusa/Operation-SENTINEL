from datetime import datetime

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Alert, Event


class AlertRepository:
    async def create_for_event(self, db: AsyncSession, event: Event) -> Alert:
        alert = Alert(
            event_id=event.id,
            title=f"{event.severity.upper()} alert for {event.service}",
            description=f"{event.classification}: {event.message}",
            severity=event.severity,
            status="open",
        )
        db.add(alert)
        await db.flush()
        return alert

    async def list_alerts(
        self,
        db: AsyncSession,
        limit: int = 50,
        severity: str | None = None,
        status: str | None = None,
    ) -> list[Alert]:
        stmt = select(Alert).order_by(Alert.created_at.desc()).limit(limit)
        if severity:
            stmt = stmt.where(Alert.severity == severity)
        if status:
            stmt = stmt.where(Alert.status == status)
        result = await db.execute(stmt)
        return list(result.scalars())

    async def active_count(self, db: AsyncSession) -> int:
        result = await db.execute(select(func.count()).select_from(Alert).where(Alert.status == "open"))
        return int(result.scalar_one())

    async def count_since(self, db: AsyncSession, since: datetime) -> int:
        result = await db.execute(select(func.count()).select_from(Alert).where(Alert.created_at >= since))
        return int(result.scalar_one())

    async def count_by_severity(self, db: AsyncSession, since: datetime | None = None) -> dict[str, int]:
        stmt: Select[tuple[str, int]] = select(Alert.severity, func.count()).group_by(Alert.severity)
        if since is not None:
            stmt = stmt.where(Alert.created_at >= since)
        result = await db.execute(stmt)
        return {severity: int(count) for severity, count in result.all()}
