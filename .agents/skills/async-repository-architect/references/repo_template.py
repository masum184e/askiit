from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class EntityRepository:
    """Canonical async repository template for askiit."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, entity_id: int) -> dict | None:
        query = text("SELECT * FROM entities WHERE id = :entity_id")
        result = await self.session.execute(query, {"entity_id": entity_id})
        row = result.mappings().one_or_none()
        return dict(row) if row else None

    async def delete(self, entity_id: int) -> bool:
        query = text("DELETE FROM entities WHERE id = :entity_id")
        result = await self.session.execute(query, {"entity_id": entity_id})
        await self.session.commit()
        return (result.rowcount or 0) > 0