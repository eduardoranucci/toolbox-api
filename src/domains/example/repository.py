from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domains.example.models import Item
from src.domains.example.schemas import ItemCreate


class ItemRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all(self) -> list[Item]:
        result = await self._session.execute(select(Item))
        return list(result.scalars().all())

    async def find_by_id(self, item_id: int) -> Item | None:
        return await self._session.get(Item, item_id)

    async def create(self, data: ItemCreate) -> Item:
        item = Item(**data.model_dump())
        self._session.add(item)
        await self._session.commit()
        await self._session.refresh(item)
        return item
