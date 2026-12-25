from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import AuthenticationError, ConflictError, NotFoundError
from app.core.formatting import normalize_student_roll
from app.core.security import hash_password, verify_password
from app.models.student import StudentCreate, StudentResponse, StudentUpdate
from app.repositories.students import StudentRepository


class StudentService:
    """Business logic for student onboarding, authentication, and profile management."""

    def __init__(self, session: AsyncSession) -> None:
        self.repo = StudentRepository(session)

    async def register_student(self, payload: StudentCreate) -> StudentResponse:
        existing_roll = await self.repo.get_by_roll(payload.roll)
        if existing_roll:
            raise ConflictError(f"Student with roll '{payload.roll}' already exists.")

        existing_email = await self.repo.get_auth_record_by_email(str(payload.email))
        if existing_email:
            raise ConflictError(f"Email '{payload.email}' is already registered.")

        hashed = hash_password(payload.password)
        return await self.repo.create(payload, password_hash=hashed)

    async def authenticate_student(self, email: str, password: str) -> StudentResponse:
        record = await self.repo.get_auth_record_by_email(email.strip().lower())
        if not record or not verify_password(password, record.password_hash):
            raise AuthenticationError("Invalid email or password.")

        student = await self.repo.get_by_roll(record.roll)
        if not student:
            raise NotFoundError("Authenticated student profile could not be loaded.")
        return student

    async def get_student(self, roll: str) -> StudentResponse:
        normalized = normalize_student_roll(roll)
        student = await self.repo.get_by_roll(normalized)
        if not student:
            raise NotFoundError(f"Student '{normalized}' not found.")
        return student

    async def search_students(
        self,
        *,
        search_term: str | None = None,
        batch: int | None = None,
        skill: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[StudentResponse]:
        safe_limit = min(max(limit, 1), 100)
        safe_offset = max(offset, 0)
        return await self.repo.search(
            search_term=search_term.strip() if search_term else None,
            batch=batch,
            skill=skill.strip() if skill else None,
            limit=safe_limit,
            offset=safe_offset,
        )

    async def update_student(self, roll: str, payload: StudentUpdate) -> StudentResponse:
        normalized = normalize_student_roll(roll)
        updated = await self.repo.update(normalized, payload)
        if not updated:
            raise NotFoundError(f"Student '{normalized}' not found.")
        return updated

    async def delete_student(self, roll: str) -> None:
        normalized = normalize_student_roll(roll)
        deleted = await self.repo.delete(normalized)
        if not deleted:
            raise NotFoundError(f"Student '{normalized}' not found.")