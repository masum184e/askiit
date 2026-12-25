from fastapi import Query

from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.student import Student

class StudentRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, student_id: str) -> Student | None:
        query = select(Student).where(
            Student.student_id == student_id,
            Student.deleted_at.is_(None),
        )

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_all(
        self,
        search: str | None = Query(
            None, max_length=100, description="Search by Student name or email or mobile"
        ),
        session: str | None = Query(None, max_length=50),
        page: int = Query(1, ge=1),
        size: int = Query(10, ge=1, le=50),
    ) -> tuple[list[Student], int]:

        query = select(Student).where(
            Student.deleted_at.is_(None)
        )

        if search:
            search_filter = f"%{search}%"

            query = query.where(
                or_(
                    Student.name.ilike(search_filter),
                    Student.email.ilike(search_filter),
                    Student.student_id.ilike(search_filter),
                )
            )

        if session:
            query = query.where(Student.session == session)

        count_query = select(func.count()).select_from(
            query.subquery()
        )

        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        query = query.order_by(Student.created_at.desc())
        query = query.offset((page - 1) * size).limit(size)

        result = await self.db.execute(query)
        students = list(result.scalars().all())

        return students, total