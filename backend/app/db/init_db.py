import asyncio
import logging

from sqlalchemy.exc import OperationalError

from app.db.models import Base
from app.db.session import engine

logger = logging.getLogger(__name__)


async def init_db(max_attempts: int = 10) -> None:
    for attempt in range(1, max_attempts + 1):
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("database initialized")
            return
        except OperationalError:
            if attempt == max_attempts:
                raise
            logger.warning("database unavailable, retrying", extra={"attempt": attempt})
            await asyncio.sleep(min(attempt, 5))
