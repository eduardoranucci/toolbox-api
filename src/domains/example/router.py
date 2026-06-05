from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.limiter import limiter
from src.domains.example.repository import ItemRepository
from src.domains.example.schemas import ItemCreate, ItemResponse
from src.domains.example.service import ItemService

router = APIRouter(prefix="/items", tags=["Items"])


def _get_item_service(db: AsyncSession = Depends(get_db)) -> ItemService:
    return ItemService(ItemRepository(db))


@router.get("/", response_model=list[ItemResponse])
@limiter.limit("50/minute")
async def list_items(
    request: Request,
    service: ItemService = Depends(_get_item_service),
) -> list[ItemResponse]:
    return await service.list_items()


@router.get("/{item_id}", response_model=ItemResponse)
@limiter.limit("50/minute")
async def get_item(
    request: Request,
    item_id: int,
    service: ItemService = Depends(_get_item_service),
) -> ItemResponse:
    item = await service.get_item(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found.")
    return item


@router.post("/", response_model=ItemResponse, status_code=201)
@limiter.limit("20/minute")
async def create_item(
    request: Request,
    data: ItemCreate,
    service: ItemService = Depends(_get_item_service),
) -> ItemResponse:
    return await service.create_item(data)
