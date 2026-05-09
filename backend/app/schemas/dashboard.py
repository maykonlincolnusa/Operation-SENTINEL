from pydantic import BaseModel

from app.schemas.alerts import AlertRead
from app.schemas.events import EventRead


class DashboardSummary(BaseModel):
    total_events: int
    active_alerts: int
    events_last_hour: int
    alerts_last_hour: int
    events_by_severity: dict[str, int]
    alerts_by_severity: dict[str, int]
    recent_events: list[EventRead]
    recent_alerts: list[AlertRead]
