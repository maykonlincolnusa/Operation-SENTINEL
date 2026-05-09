from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.alerts import AlertRepository
from app.schemas.alerts import AlertRead

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertRead])
async def list_alerts(
    limit: int = 50,
    severity: str | None = None,
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[AlertRead]:
    limit = min(max(limit, 1), 200)
    return await AlertRepository().list_alerts(db, limit=limit, severity=severity, status=status)
