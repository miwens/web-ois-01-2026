from fastapi import APIRouter, HTTPException, status

from app import storage
from app.schemas import Club, ClubCreate, ClubUpdate, ErrorResponse, Room

router = APIRouter(prefix="/api", tags=["Справочники"])

NOT_FOUND = {404: {"model": ErrorResponse, "description": "Клуб не найден"}}
CONFLICT = {409: {"model": ErrorResponse, "description": "Конфликт: название занято или есть мероприятия"}}


def get_club_or_404(club_id: int) -> dict:
    club = storage.CLUBS.get(club_id)
    if club is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клуб не найден")
    return club


def name_taken(name: str, exclude_id: int | None = None) -> bool:
    """Проверяет, есть ли клуб с таким названием (без учёта регистра)."""
    lowered = name.lower()
    for club in storage.CLUBS.values():
        if club["id"] == exclude_id:
            continue
        if club["name"].lower() == lowered:
            return True
    return False


@router.get("/clubs", response_model=list[Club], summary="Клубы")
def list_clubs():
    return list(storage.CLUBS.values())


@router.get(
    "/clubs/{club_id}",
    response_model=Club,
    responses=NOT_FOUND,
    summary="Один клуб",
)
def get_club(club_id: int):
    return get_club_or_404(club_id)


@router.post(
    "/clubs",
    response_model=Club,
    status_code=status.HTTP_201_CREATED,
    responses=CONFLICT,
    summary="Создать клуб",
)
def create_club(payload: ClubCreate):
    """Создаёт клуб. Название уникально без учёта регистра, пробелы по краям обрезаются."""
    if name_taken(payload.name):
        raise HTTPException(status.HTTP_409_CONFLICT, f"Клуб с названием «{payload.name}» уже есть")
    club = {"id": storage.next_club_id(), "name": payload.name}
    storage.CLUBS[club["id"]] = club
    return club


@router.patch(
    "/clubs/{club_id}",
    response_model=Club,
    responses={**NOT_FOUND, **CONFLICT},
    summary="Переименовать клуб",
)
def update_club(club_id: int, payload: ClubUpdate):
    """Меняет название клуба. Проверяет уникальность без учёта регистра."""
    club = get_club_or_404(club_id)
    if name_taken(payload.name, exclude_id=club_id):
        raise HTTPException(status.HTTP_409_CONFLICT, f"Клуб с названием «{payload.name}» уже есть")
    club["name"] = payload.name
    return club


@router.delete(
    "/clubs/{club_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={**NOT_FOUND, **CONFLICT},
    summary="Удалить клуб",
)
def delete_club(club_id: int):
    """Удаляет клуб, если у него нет мероприятий."""
    get_club_or_404(club_id)
    event_count = sum(1 for e in storage.EVENTS.values() if e["club_id"] == club_id)
    if event_count > 0:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"У клуба {event_count} мероприятий, удаление невозможно",
        )
    del storage.CLUBS[club_id]


@router.get("/rooms", response_model=list[Room], summary="Аудитории")
def list_rooms():
    return list(storage.ROOMS.values())
