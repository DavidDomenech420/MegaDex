

from typing import Any

from pydantic import BaseModel


class ItemLocationOut(BaseModel):
    location_id: int
    location_slug: str
    location_names: dict[str, str]
    how_to_get: dict[str, Any]
    is_hidden: bool

class ItemListItem(BaseModel):
    id: int
    slug: str
    names: dict[str, str]
    cost: int
    sprite_url: str | None
    effect_entries: dict[str, str]
    introduced_generation_id: int
    category_slug: str
    category_names: dict[str, str]
    locations: list[ItemLocationOut]

class PaginatedItemResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[ItemListItem]