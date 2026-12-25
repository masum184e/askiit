from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.spl import SPLCategory, SPLCreate, SPLResponse, SPLUpdate


class SPLRepository:
    """Data-access layer for Software Project Lab (SPL-1/2/3) records."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: SPLCreate) -> SPLResponse:
        insert_spl = text("""
            INSERT INTO spls (
                title, category, description, supervisor,
                tech_stack, repo_url, live_url, year
            )
            VALUES (
                :title, :category, :description, :supervisor,
                :tech_stack, :repo_url, :live_url, :year
            )
            RETURNING id, title, category, description, supervisor,
                      tech_stack, repo_url, live_url, year, created_at
        """)
        params = {
            "title": payload.title,
            "category": payload.category.value,
            "description": payload.description,
            "supervisor": payload.supervisor,
            "tech_stack": payload.tech_stack,
            "repo_url": str(payload.repo_url) if payload.repo_url else None,
            "live_url": str(payload.live_url) if payload.live_url else None,
            "year": payload.year,
        }
        result = await self.session.execute(insert_spl, params)
        spl_row = dict(result.mappings().one())

        if payload.student_rolls:
            insert_member = text("""
                INSERT INTO spl_members (spl_id, student_roll)
                VALUES (:spl_id, :student_roll)
            """)
            await self.session.execute(
                insert_member,
                [{"spl_id": spl_row["id"], "student_roll": r} for r in payload.student_rolls],
            )

        await self.session.commit()
        spl_row["student_rolls"] = payload.student_rolls
        return SPLResponse.model_validate(spl_row)

    async def get_by_id(self, spl_id: int) -> SPLResponse | None:
        query = text("""
            SELECT
                s.id, s.title, s.category, s.description, s.supervisor,
                s.tech_stack, s.repo_url, s.live_url, s.year, s.created_at,
                COALESCE(
                    ARRAY_AGG(sm.student_roll) FILTER (WHERE sm.student_roll IS NOT NULL),
                    '{}'
                ) AS student_rolls
            FROM spls s
            LEFT JOIN spl_members sm ON sm.spl_id = s.id
            WHERE s.id = :spl_id
            GROUP BY s.id
        """)
        result = await self.session.execute(query, {"spl_id": spl_id})
        row = result.mappings().one_or_none()
        return SPLResponse.model_validate(dict(row)) if row else None

    async def search(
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
        query = text("""
            SELECT
                s.id, s.title, s.category, s.description, s.supervisor,
                s.tech_stack, s.repo_url, s.live_url, s.year, s.created_at,
                COALESCE(
                    ARRAY_AGG(sm.student_roll) FILTER (WHERE sm.student_roll IS NOT NULL),
                    '{}'
                ) AS student_rolls
            FROM spls s
            LEFT JOIN spl_members sm ON sm.spl_id = s.id
            WHERE (:category IS NULL OR s.category = :category)
              AND (:supervisor IS NULL OR s.supervisor ILIKE :supervisor_pattern)
              AND (:tech IS NULL OR :tech = ANY(s.tech_stack))
              AND (:student_roll IS NULL OR EXISTS (
                  SELECT 1 FROM spl_members m2
                  WHERE m2.spl_id = s.id AND m2.student_roll = :student_roll
              ))
              AND (:keyword IS NULL OR s.title ILIKE :kw_pattern OR s.description ILIKE :kw_pattern)
            GROUP BY s.id
            ORDER BY s.year DESC, s.id DESC
            LIMIT :limit OFFSET :offset
        """)
        params = {
            "category": category.value if category else None,
            "supervisor": supervisor,
            "supervisor_pattern": f"%{supervisor}%" if supervisor else None,
            "tech": tech,
            "student_roll": student_roll,
            "keyword": keyword,
            "kw_pattern": f"%{keyword}%" if keyword else None,
            "limit": limit,
            "offset": offset,
        }
        result = await self.session.execute(query, params)
        return [SPLResponse.model_validate(dict(r)) for r in result.mappings().all()]

    async def update(self, spl_id: int, payload: SPLUpdate) -> SPLResponse | None:
        updates = payload.model_dump(exclude_unset=True)
        if not updates:
            return await self.get_by_id(spl_id)

        if "category" in updates and updates["category"] is not None:
            updates["category"] = updates["category"].value
        for url_field in ("repo_url", "live_url"):
            if url_field in updates and updates[url_field] is not None:
                updates[url_field] = str(updates[url_field])

        set_clause = ", ".join(f"{col} = :{col}" for col in updates)
        query = text(f"""
            UPDATE spls
            SET {set_clause}
            WHERE id = :spl_id
            RETURNING id
        """)
        result = await self.session.execute(query, {**updates, "spl_id": spl_id})
        await self.session.commit()
        if not result.scalar_one_or_none():
            return None
        return await self.get_by_id(spl_id)

    async def delete(self, spl_id: int) -> bool:
        query = text("DELETE FROM spls WHERE id = :spl_id")
        result = await self.session.execute(query, {"spl_id": spl_id})
        await self.session.commit()
        return (result.rowcount or 0) > 0