from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.student import StudentCreate, StudentResponse, StudentUpdate


class StudentRepository:
    """Data-access layer for student records using parameterized async SQL."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: StudentCreate, password_hash: str) -> StudentResponse:
        query = text("""
            INSERT INTO students (
                roll, name, email, password_hash, batch, session,
                bio, github_url, linkedin_url, codeforces_handle, skills
            )
            VALUES (
                :roll, :name, :email, :password_hash, :batch, :session,
                :bio, :github_url, :linkedin_url, :codeforces_handle, :skills
            )
            RETURNING
                id, roll, name, email, batch, session, bio,
                github_url, linkedin_url, codeforces_handle, skills,
                created_at, updated_at
        """)
        params = {
            "roll": payload.roll,
            "name": payload.name,
            "email": str(payload.email),
            "password_hash": password_hash,
            "batch": payload.batch,
            "session": payload.session,
            "bio": payload.bio,
            "github_url": str(payload.github_url) if payload.github_url else None,
            "linkedin_url": str(payload.linkedin_url) if payload.linkedin_url else None,
            "codeforces_handle": payload.codeforces_handle,
            "skills": payload.skills,
        }
        result = await self.session.execute(query, params)
        await self.session.commit()
        row = result.mappings().one()
        return StudentResponse.model_validate(dict(row))

    async def get_by_roll(self, roll: str) -> StudentResponse | None:
        query = text("""
            SELECT
                id, roll, name, email, batch, session, bio,
                github_url, linkedin_url, codeforces_handle, skills,
                created_at, updated_at
            FROM students
            WHERE roll = :roll
        """)
        result = await self.session.execute(query, {"roll": roll})
        row = result.mappings().one_or_none()
        return StudentResponse.model_validate(dict(row)) if row else None

    async def get_by_email(self, email: str) -> dict | None:
        """Internal lookup returning password_hash for authentication verification."""
        query = text("""
            SELECT id, roll, name, email, password_hash, batch
            FROM students
            WHERE email = :email
        """)
        result = await self.session.execute(query, {"email": email})
        row = result.mappings().one_or_none()
        return dict(row) if row else None

    async def search(
        self,
        *,
        search_term: str | None = None,
        batch: int | None = None,
        skill: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[StudentResponse]:
        query = text("""
            SELECT
                id, roll, name, email, batch, session, bio,
                github_url, linkedin_url, codeforces_handle, skills,
                created_at, updated_at
            FROM students
            WHERE (:batch IS NULL OR batch = :batch)
              AND (:skill IS NULL OR :skill = ANY(skills))
              AND (
                  :search_term IS NULL
                  OR name ILIKE :pattern
                  OR roll ILIKE :pattern
                  OR bio ILIKE :pattern
              )
            ORDER BY batch DESC, roll ASC
            LIMIT :limit OFFSET :offset
        """)
        params = {
            "batch": batch,
            "skill": skill,
            "search_term": search_term,
            "pattern": f"%{search_term}%" if search_term else None,
            "limit": limit,
            "offset": offset,
        }
        result = await self.session.execute(query, params)
        return [StudentResponse.model_validate(dict(r)) for r in result.mappings().all()]

    async def update(self, roll: str, payload: StudentUpdate) -> StudentResponse | None:
        updates = payload.model_dump(exclude_unset=True)
        if not updates:
            return await self.get_by_roll(roll)

        for url_field in ("github_url", "linkedin_url"):
            if url_field in updates and updates[url_field] is not None:
                updates[url_field] = str(updates[url_field])

        set_clause = ", ".join(f"{col} = :{col}" for col in updates)
        query = text(f"""
            UPDATE students
            SET {set_clause}, updated_at = NOW()
            WHERE roll = :roll
            RETURNING
                id, roll, name, email, batch, session, bio,
                github_url, linkedin_url, codeforces_handle, skills,
                created_at, updated_at
        """)
        result = await self.session.execute(query, {**updates, "roll": roll})
        await self.session.commit()
        row = result.mappings().one_or_none()
        return StudentResponse.model_validate(dict(row)) if row else None

    async def delete(self, roll: str) -> bool:
        query = text("DELETE FROM students WHERE roll = :roll")
        result = await self.session.execute(query, {"roll": roll})
        await self.session.commit()
        return (result.rowcount or 0) > 0