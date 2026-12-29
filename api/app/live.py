import asyncio
import json
import logging
from dataclasses import dataclass, field

import psycopg
from sqlalchemy import select, func, make_url
from sqlalchemy.orm import Session

from app.db import DATABASE_URL
from app.models import FREE_SEATS, Event

CHANNEL = "seats"
logger= logging.getLogger("app.live")

LISTEN_DSN = make_url(DATABASE_URL).set(drivername="postgresql").render_as_string(hide_password=False)

def notify_seats(session: Session, event_id: int) -> None:
    row = session.execute(
        select(FREE_SEATS, Event.status).where(Event.id == event_id)
    ).first()
    if row is None:
        return
    free, status_ = row
    payload = json.dumps({"event_id": event_id, "free_seats": free, "status": status_})
    session.execute(select(func.pg_notify(CHANNEL, payload)))

def seats_snapshot(session: Session) -> list[dict]:
    rows = session.execute(
        select(Event.id, FREE_SEATS, Event.status).where(
            Event.status == "published", Event.starts_at > func.now()
        )
    ).all()
    return [{"event_id": eid, "free_seats": free, "status": status} for eid, free, status in rows]

@dataclass(eq=False)
class Subscription:
    queue: asyncio.Queue[str] = field(default_factory=lambda: asyncio.Queue(maxsize=100))
    dropped: bool = False


class SeatsHub:

    def __init__(self) -> None:
        self._subscriptions: set[Subscription] = set()

    @property
    def size(self) -> int:
        return len(self._subscriptions)

    def subscribe(self) -> Subscription:
        subscription = Subscription()
        self._subscriptions.add(subscription)
        return subscription

    def unsubscribe(self, subscription: Subscription) -> None:
        self._subscriptions.discard(subscription)

    def publish(self, payload: str) -> None:
        for subscription in list(self._subscriptions):
            try:
                subscription.queue.put_nowait(payload)
            except asyncio.QueueFull:
                subscription.dropped = True
                self._subscriptions.discard(subscription)

    async def listen(self) -> None:
        """Одно соединение LISTEN на весь процесс. Оборвалось — через 2 секунды заново."""
        while True:
            try:
                async with await psycopg.AsyncConnection.connect(LISTEN_DSN, autocommit=True) as conn:
                    await conn.execute(f"LISTEN {CHANNEL}")
                    logger.info("live: слушаю канал %s", CHANNEL)
                    async for notify in conn.notifies():
                        self.publish(notify.payload)
            except psycopg.OperationalError as exc:
                logger.warning("live: нет соединения с базой (%s), повтор через 2 с", exc)
                await asyncio.sleep(2)

hub = SeatsHub()

class ViewersHub:
    def __init__(self) -> None:
        self._counts: dict[int, int] = {}
        self._subs: dict[int, set[asyncio.Queue[str]]] = {}

    def viewers(self, event_id: int) -> int:
        return self._counts.get(event_id, 0)

    def add(self, event_id: int, q: asyncio.Queue[str]) -> None:
        self._counts[event_id] = self._counts.get(event_id, 0) + 1
        self._subs.setdefault(event_id, set()).add(q)
        self._broadcast(event_id)

    def remove(self, event_id: int, q: asyncio.Queue[str]) -> None:
        if event_id in self._counts:
            self._counts[event_id] -= 1
            if self._counts[event_id] <= 0:
                self._counts.pop(event_id, None)
        if event_id in self._subs:
            self._subs[event_id].discard(q)
        self._broadcast(event_id)

    def _broadcast(self, event_id: int) -> None:
        payload = json.dumps({"event_id": event_id, "viewers": self.viewers(event_id)})
        for q in list(self._subs.get(event_id, ())):
            try:
                q.put_nowait(payload)
            except asyncio.QueueFull:
                pass

viewers_hub = ViewersHub()
