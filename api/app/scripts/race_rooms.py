"""Гонка за аудиторию: три одновременных создания мероприятия в одной аудитории."""
import asyncio
from datetime import datetime, timedelta, timezone

import httpx

BASE = "http://127.0.0.1:8000"
TOMSK = timezone(timedelta(hours=7))


def payload(club_id: int, room_id: int, title: str, starts: datetime, ends: datetime) -> dict:
    return {
        "title": title,
        "description": "race test",
        "club_id": club_id,
        "room_id": room_id,
        "starts_at": starts.isoformat(),
        "ends_at": ends.isoformat(),
        "capacity": 10,
    }


async def create(client: httpx.AsyncClient, data: dict) -> tuple[int, dict]:
    r = await client.post(f"{BASE}/api/events", json=data)
    try:
        body = r.json()
    except Exception:
        body = {"text": r.text}
    return r.status_code, body


async def main():
    start = datetime(2026, 12, 10, 15, 0, tzinfo=TOMSK)
    end = datetime(2026, 12, 10, 17, 0, tzinfo=TOMSK)
    async with httpx.AsyncClient(timeout=10) as client:
        tasks = [
            create(client, payload(1, 1, f"Гонка {i}", start, end))
            for i in range(1, 4)
        ]
        results = await asyncio.gather(*tasks)
        for i, (code, body) in enumerate(results, 1):
            print(f"Запрос {i}: {code} — {body}")


if __name__ == "__main__":
    asyncio.run(main())
