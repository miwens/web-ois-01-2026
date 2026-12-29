from collections.abc import AsyncIterable

import psycopg
from fastapi.sse import EventSourceResponse, ServerSentEvent
from starlette.concurrency import run_in_threadpool

from app.db import SessionLocal
from app.live import hub, seats_snapshot

import asyncio
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from app.live import viewers_hub

import json

router = APIRouter(prefix="/api/live", tags=["Реальное время"])

def load_snapshot() -> list[dict]:
    with SessionLocal() as session:
        return seats_snapshot(session)

@router.get("/seats", response_class=EventSourceResponse, summary="Поток свободных мест")
async def seats_stream() -> AsyncIterable[ServerSentEvent]:
    subscription = hub.subscribe()
    try:
        snapshot = await run_in_threadpool(load_snapshot)
        yield ServerSentEvent(event="snapshot", data=snapshot, retry=3000)
        while not (subscription.dropped and subscription.queue.empty()):
            payload = await subscription.queue.get()
            yield ServerSentEvent(event="seats", raw_data=payload)
    finally:
        hub.unsubscribe(subscription)

@router.get("/events/{event_id}/viewers")
async def viewers_stream(event_id: int, request: Request):
    q: asyncio.Queue[str] = asyncio.Queue(maxsize=100)
    viewers_hub.add(event_id, q)

    async def gen():
        try:
            yield f"data: {json.dumps({'event_id': event_id, 'viewers': viewers_hub.viewers(event_id)})}\n\n"
            while True:
                if await request.is_disconnected():
                    break
                try:
                    payload = await asyncio.wait_for(q.get(), timeout=3)
                    yield f"data: {payload}\n\n"
                except asyncio.TimeoutError:
                    yield ": ping\n\n"
        finally:
            viewers_hub.remove(event_id, q)

    return StreamingResponse(gen(), media_type="text/event-stream")
