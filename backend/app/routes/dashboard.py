from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.alerts import AlertRepository
from app.repositories.events import EventRepository
from app.schemas.dashboard import DashboardSummary

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def dashboard_summary(db: AsyncSession = Depends(get_db)) -> DashboardSummary:
    events = EventRepository()
    alerts = AlertRepository()
    one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)

    return DashboardSummary(
        total_events=await events.total_count(db),
        active_alerts=await alerts.active_count(db),
        events_last_hour=await events.count_since(db, one_hour_ago),
        alerts_last_hour=await alerts.count_since(db, one_hour_ago),
        events_by_severity=await events.count_by_severity(db),
        alerts_by_severity=await alerts.count_by_severity(db),
        recent_events=await events.list_recent(db, limit=25),
        recent_alerts=await alerts.list_alerts(db, limit=25, status="open"),
    )
