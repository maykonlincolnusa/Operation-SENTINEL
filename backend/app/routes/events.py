from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.events import EventRepository
from app.schemas.events import EventCreate, EventIngestResponse, EventRead

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", response_model=EventIngestResponse, status_code=status.HTTP_201_CREATED)
async def receive_event(
    payload: EventCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> EventIngestResponse:
    result = await request.app.state.event_service.ingest(db, payload)
    return EventIngestResponse(event=result.event, alert=result.alert)


@router.get("", response_model=list[EventRead])
async def list_events(limit: int = 50, db: AsyncSession = Depends(get_db)) -> list[EventRead]:
    limit = min(max(limit, 1), 200)
    return await EventRepository().list_recent(db, limit=limit)
