from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.achievement import AchievementCreate, AchievementResponse, AchievementUpdate


class AchievementRepository:
    """Data-access layer for student achievements and competition awards."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: AchievementCreate) -> AchievementResponse:
        insert_award = text("""
            INSERT INTO achievements (
                title, event_name, position, category,
                description, achieved_date, proof_url
            )
            VALUES (
                :title, :event_name, :position, :category,
                :description, :achieved_date, :proof_url
            )
            RETURNING id, title, event_name, position, category,
                      description, achieved_date, proof_url, created_at
        """)
        params = {
            "title": payload.title,
            "event_name": payload.event_name,
            "position": payload.position,
            "category": payload.category,
            "description": payload.description,
            "achieved_date": payload.achieved_date,
            "proof_url": str(payload.proof_url) if payload.proof_url else None,
        }
        result = await self.session.execute(insert_award, params)
        award_row = dict(result.mappings().one())

        if payload.student_rolls:
            insert_recipient = text("""
                INSERT INTO achievement_recipients (achievement_id, student_roll)
                VALUES (:achievement_id, :student_roll)
            """)
            await self.session.execute(
                insert_recipient,
                [
                    {"achievement_id": award_row["id"], "student_roll": r}
                    for r in payload.student_rolls
                ],
            )

        await self.session.commit()
        award_row["student_rolls"] = payload.student_rolls
        return AchievementResponse.model_validate(award_row)

    async def get_by_id(self, achievement_id: int) -> AchievementResponse | None:
        query = text("""
            SELECT
                a.id, a.title, a.event_name, a.position, a.category,
                a.description, a.achieved_date, a.proof_url, a.created_at,
                COALESCE(
                    ARRAY_AGG(ar.student_roll) FILTER (WHERE ar.student_roll IS NOT NULL),
                    '{}'
                ) AS student_rolls
            FROM achievements a
            LEFT JOIN achievement_recipients ar ON ar.achievement_id = a.id
            WHERE a.id = :achievement_id
            GROUP BY a.id
        """)
        result = await self.session.execute(query, {"achievement_id": achievement_id})
        row = result.mappings().one_or_none()
        return AchievementResponse.model_validate(dict(row)) if row else None

    async def search(
        self,
        *,
        student_roll: str | None = None,
        category: str | None = None,
        keyword: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[AchievementResponse]:
        query = text("""
            SELECT
                a.id, a.title, a.event_name, a.position, a.category,
                a.description, a.achieved_date, a.proof_url, a.created_at,
                COALESCE(
                    ARRAY_AGG(ar.student_roll) FILTER (WHERE ar.student_roll IS NOT NULL),
                    '{}'
                ) AS student_rolls
            FROM achievements a
            LEFT JOIN achievement_recipients ar ON ar.achievement_id = a.id
            WHERE (:category IS NULL OR a.category ILIKE :category)
              AND (:student_roll IS NULL OR EXISTS (
                  SELECT 1 FROM achievement_recipients r2
                  WHERE r2.achievement_id = a.id AND r2.student_roll = :student_roll
              ))
              AND (
                  :keyword IS NULL
                  OR a.title ILIKE :kw_pattern
                  OR a.event_name ILIKE :kw_pattern
                  OR a.position ILIKE :kw_pattern
              )
            GROUP BY a.id
            ORDER BY a.achieved_date DESC NULLS LAST, a.id DESC
            LIMIT :limit OFFSET :offset
        """)
        params = {
            "category": category,
            "student_roll": student_roll,
            "keyword": keyword,
            "kw_pattern": f"%{keyword}%" if keyword else None,
            "limit": limit,
            "offset": offset,
        }
        result = await self.session.execute(query, params)
        return [AchievementResponse.model_validate(dict(r)) for r in result.mappings().all()]

    async def update(
        self, achievement_id: int, payload: AchievementUpdate
    ) -> AchievementResponse | None:
        updates = payload.model_dump(exclude_unset=True)
        if not updates:
            return await self.get_by_id(achievement_id)

        if "proof_url" in updates and updates["proof_url"] is not None:
            updates["proof_url"] = str(updates["proof_url"])

        set_clause = ", ".join(f"{col} = :{col}" for col in updates)
        query = text(f"""
            UPDATE achievements
            SET {set_clause}
            WHERE id = :achievement_id
            RETURNING id
        """)
        result = await self.session.execute(query, {**updates, "achievement_id": achievement_id})
        await self.session.commit()
        if not result.scalar_one_or_none():
            return None
        return await self.get_by_id(achievement_id)

    async def delete(self, achievement_id: int) -> bool:
        query = text("DELETE FROM achievements WHERE id = :achievement_id")
        result = await self.session.execute(query, {"achievement_id": achievement_id})
        await self.session.commit()
        return (result.rowcount or 0) > 0