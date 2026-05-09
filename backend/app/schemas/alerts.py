from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AlertRead(BaseModel):
    id: UUID
    event_id: UUID
    title: str
    description: str
    severity: str
    status: str
    created_at: datetime
    acknowledged_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
