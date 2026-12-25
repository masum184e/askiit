
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.student import (
    StudentCreate,
    StudentResponse,
    StudentUpdate,
)


class StudentRepository:
    """Data-access layer for student records using async SQL."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: StudentCreate) -> StudentResponse:
        query = text("""
            INSERT INTO students (
                student_id,
                name,
                email,
                mobile,
                image,
                session,
                address,
                internship_company,
                internship_technology,
                codeforces_handle,
                leetcode_handle
            )
            VALUES (
                :student_id,
                :name,
                :email,
                :mobile,
                :image,
                :session,
                :address,
                :internship_company,
                :internship_technology,
                :codeforces_handle,
                :leetcode_handle
            )
            RETURNING *
        """)

        params = payload.model_dump()

        result = await self.session.execute(query, params)
        await self.session.commit()

        row = result.mappings().one()
        return StudentResponse.model_validate(dict(row))

    async def get_by_id(self, student_id: str) -> StudentResponse | None:
        query = text("""
            SELECT *
            FROM students
            WHERE student_id = :student_id
              AND deleted_at IS NULL
        """)

        result = await self.session.execute(
            query, {"student_id": student_id}
        )

        row = result.mappings().one_or_none()

        return StudentResponse.model_validate(dict(row)) if row else None

    async def get_by_email(self, email: str) -> dict | None:
        query = text("""
            SELECT *
            FROM students
            WHERE email = :email
              AND deleted_at IS NULL
        """)

        result = await self.session.execute(
            query, {"email": email}
        )

        row = result.mappings().one_or_none()

        return dict(row) if row else None

    async def search(
        self,
        *,
        search_term: str | None = None,
        session: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[StudentResponse]:

        query = text("""
            SELECT *
            FROM students
            WHERE deleted_at IS NULL
              AND (:session IS NULL OR session = :session)
              AND (
                  :search_term IS NULL
                  OR name ILIKE :pattern
                  OR student_id ILIKE :pattern
                  OR email ILIKE :pattern
                  OR codeforces_handle ILIKE :pattern
                  OR leetcode_handle ILIKE :pattern
              )
            ORDER BY created_at DESC
            LIMIT :limit OFFSET :offset
        """)

        params = {
            "session": session,
            "search_term": search_term,
            "pattern": f"%{search_term}%" if search_term else None,
            "limit": limit,
            "offset": offset,
        }

        result = await self.session.execute(query, params)

        return [
            StudentResponse.model_validate(dict(row))
            for row in result.mappings().all()
        ]

    async def update(
        self,
        student_id: str,
        payload: StudentUpdate,
    ) -> StudentResponse | None:

        updates = payload.model_dump(exclude_unset=True)

        if not updates:
            return await self.get_by_id(student_id)

        allowed_fields = {
            "name",
            "email",
            "mobile",
            "image",
            "session",
            "address",
            "internship_company",
            "internship_technology",
            "codeforces_handle",
            "leetcode_handle",
        }

        updates = {
            key: value
            for key, value in updates.items()
            if key in allowed_fields
        }

        if not updates:
            return await self.get_by_id(student_id)

        set_clause = ", ".join(
            f"{column} = :{column}" for column in updates
        )

        query = text(f"""
            UPDATE students
            SET {set_clause}, updated_at = NOW()
            WHERE student_id = :student_id
              AND deleted_at IS NULL
            RETURNING *
        """)

        result = await self.session.execute(
            query,
            {**updates, "student_id": student_id},
        )

        await self.session.commit()

        row = result.mappings().one_or_none()

        return StudentResponse.model_validate(dict(row)) if row else None

    async def delete(self, student_id: str) -> bool:
        """Soft-delete a student."""

        query = text("""
            UPDATE students
            SET deleted_at = NOW(),
                updated_at = NOW()
            WHERE student_id = :student_id
              AND deleted_at IS NULL
        """)

        result = await self.session.execute(
            query, {"student_id": student_id}
        )

        await self.session.commit()

        return (result.rowcount or 0) > 0
