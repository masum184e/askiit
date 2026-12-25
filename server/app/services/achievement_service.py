from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import NotFoundError, ValidationError
from app.core.formatting import normalize_student_roll
from app.models.achievement import AchievementCreate, AchievementResponse, AchievementUpdate
from app.repositories.achievements import AchievementRepository
from app.repositories.students import StudentRepository


class AchievementService:
    """Business logic for student awards, hackathons, and competitive programming achievements."""

    def __init__(self, session: AsyncSession) -> None:
        self.achievement_repo = AchievementRepository(session)
        self.student_repo = StudentRepository(session)

    async def create_achievement(self, payload: AchievementCreate) -> AchievementResponse:
        normalized_rolls = list(
            dict.fromkeys(normalize_student_roll(r) for r in payload.student_rolls)
        )
        if not normalized_rolls:
            raise ValidationError("At least one valid recipient roll number is required.")

        for roll in normalized_rolls:
            student = await self.student_repo.get_by_roll(roll)
            if not student:
                raise ValidationError(f"Recipient '{roll}' does not exist in student directory.")

        clean_payload = payload.model_copy(update={"student_rolls": normalized_rolls})
        return await self.achievement_repo.create(clean_payload)

    async def get_achievement(self, achievement_id: int) -> AchievementResponse:
        award = await self.achievement_repo.get_by_id(achievement_id)
        if not award:
            raise NotFoundError(f"Achievement with ID {achievement_id} not found.")
        return award

    async def search_achievements(
        self,
        *,
        student_roll: str | None = None,
        category: str | None = None,
        keyword: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[AchievementResponse]:
        normalized_roll = normalize_student_roll(student_roll) if student_roll else None
        safe_limit = min(max(limit, 1), 100)
        safe_offset = max(offset, 0)

        return await self.achievement_repo.search(
            student_roll=normalized_roll,
            category=category.strip() if category else None,
            keyword=keyword.strip() if keyword else None,
            limit=safe_limit,
            offset=safe_offset,
        )

    async def update_achievement(
        self, achievement_id: int, payload: AchievementUpdate
    ) -> AchievementResponse:
        updated = await self.achievement_repo.update(achievement_id, payload)
        if not updated:
            raise NotFoundError(f"Achievement with ID {achievement_id} not found.")
        return updated

    async def delete_achievement(self, achievement_id: int) -> None:
        deleted = await self.achievement_repo.delete(achievement_id)
        if not deleted:
            raise NotFoundError(f"Achievement with ID {achievement_id} not found.")