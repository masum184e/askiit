from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import NotFoundError, ValidationError
from app.core.formatting import normalize_student_roll
from app.models.spl import SPLCategory, SPLCreate, SPLResponse, SPLUpdate
from app.repositories.spls import SPLRepository
from app.repositories.students import StudentRepository


class SPLService:
    """Business logic for Software Project Lab (SPL-1, SPL-2, SPL-3) workflows."""

    def __init__(self, session: AsyncSession) -> None:
        self.spl_repo = SPLRepository(session)
        self.student_repo = StudentRepository(session)

    async def create_spl(self, payload: SPLCreate) -> SPLResponse:
        normalized_rolls = list(
            dict.fromkeys(normalize_student_roll(r) for r in payload.student_rolls)
        )
        if not normalized_rolls:
            raise ValidationError("At least one valid student roll is required for an SPL project.")

        for roll in normalized_rolls:
            student = await self.student_repo.get_by_roll(roll)
            if not student:
                raise ValidationError(f"Team member '{roll}' does not exist in student directory.")

        clean_payload = payload.model_copy(update={"student_rolls": normalized_rolls})
        return await self.spl_repo.create(clean_payload)

    async def get_spl(self, spl_id: int) -> SPLResponse:
        spl = await self.spl_repo.get_by_id(spl_id)
        if not spl:
            raise NotFoundError(f"SPL project with ID {spl_id} not found.")
        return spl

    async def search_spls(
        self,
        *,
        category: SPLCategory | None = None,
        supervisor: str | None = None,
        tech: str | None = None,
        student_roll: str | None = None,
        keyword: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[SPLResponse]:
        normalized_roll = normalize_student_roll(student_roll) if student_roll else None
        safe_limit = min(max(limit, 1), 100)
        safe_offset = max(offset, 0)

        return await self.spl_repo.search(
            category=category,
            supervisor=supervisor.strip() if supervisor else None,
            tech=tech.strip() if tech else None,
            student_roll=normalized_roll,
            keyword=keyword.strip() if keyword else None,
            limit=safe_limit,
            offset=safe_offset,
        )

    async def update_spl(self, spl_id: int, payload: SPLUpdate) -> SPLResponse:
        updated = await self.spl_repo.update(spl_id, payload)
        if not updated:
            raise NotFoundError(f"SPL project with ID {spl_id} not found.")
        return updated

    async def delete_spl(self, spl_id: int) -> None:
        deleted = await self.spl_repo.delete(spl_id)
        if not deleted:
            raise NotFoundError(f"SPL project with ID {spl_id} not found.")