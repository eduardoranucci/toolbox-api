from src.domains.example.repository import ItemRepository
from src.domains.example.schemas import ItemCreate, ItemResponse


class ItemService:
    def __init__(self, repository: ItemRepository) -> None:
        self._repository = repository

    async def list_items(self) -> list[ItemResponse]:
        items = await self._repository.find_all()
        return [ItemResponse.model_validate(item) for item in items]

    async def get_item(self, item_id: int) -> ItemResponse | None:
        item = await self._repository.find_by_id(item_id)
        if item is None:
            return None
        return ItemResponse.model_validate(item)

    async def create_item(self, data: ItemCreate) -> ItemResponse:
        item = await self._repository.create(data)
        return ItemResponse.model_validate(item)
