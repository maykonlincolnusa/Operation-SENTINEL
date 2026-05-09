from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.alerts import AlertRead


class EventCreate(BaseModel):
    source: str = Field(..., min_length=1, max_length=120)
    event_type: str = Field(..., min_length=1, max_length=80)
    service: str = Field(..., min_length=1, max_length=120)
    environment: str = Field(default="production", min_length=1, max_length=80)
    message: str = Field(..., min_length=1)
    payload: dict[str, Any] = Field(default_factory=dict)


class EventRead(BaseModel):
    id: UUID
    source: str
    event_type: str
    service: str
    environment: str
    message: str
    payload: dict[str, Any]
    severity: str
    classification: str
    confidence: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EventIngestResponse(BaseModel):
    event: EventRead
    alert: AlertRead | None = None
