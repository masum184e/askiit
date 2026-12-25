from fastapi import APIRouter, Query, status
from app.models.achievement import AchievementCreate, AchievementResponse, AchievementUpdate
from app.routers.dependencies import AchievementServiceDep

router = APIRouter()


@router.post("/", response_model=AchievementResponse, status_code=status.HTTP_201_CREATED)
async def create_achievement(
    payload: AchievementCreate,
    service: AchievementServiceDep,
) -> AchievementResponse:
    return await service.create_achievement(payload)


@router.get("/", response_model=list[AchievementResponse])
async def list_achievements(
    service: AchievementServiceDep,
    student_roll: str | None = Query(default=None),
    category: str | None = Query(default=None),
    q: str | None = Query(default=None, description="Keyword in title, event, or position"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[AchievementResponse]:
    return await service.search_achievements(
        student_roll=student_roll,
        category=category,
        keyword=q,
        limit=limit,
        offset=offset,
    )


@router.get("/{achievement_id}", response_model=AchievementResponse)
async def get_achievement(
    achievement_id: int,
    service: AchievementServiceDep,
) -> AchievementResponse:
    return await service.get_achievement(achievement_id)


@router.patch("/{achievement_id}", response_model=AchievementResponse)
async def update_achievement(
    achievement_id: int,
    payload: AchievementUpdate,
    service: AchievementServiceDep,
) -> AchievementResponse:
    return await service.update_achievement(achievement_id, payload)


@router.delete("/{achievement_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_achievement(
    achievement_id: int,
    service: AchievementServiceDep,
) -> None:
    await service.delete_achievement(achievement_id)