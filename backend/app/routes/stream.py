from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/stream", tags=["stream"])


@router.get("")
async def stream(request: Request) -> StreamingResponse:
    async def event_generator():
        async for message in request.app.state.stream.subscribe():
            if await request.is_disconnected():
                break
            yield message

    return StreamingResponse(event_generator(), media_type="text/event-stream")
