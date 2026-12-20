
from pydantic import BaseModel


class AbilityPokemonItem(BaseModel):
    id: int
    slug: str
    names: dict[str, str]
    sprite_url: str | None
    slot: int

class AbilityListItem(BaseModel):
    id: int
    slug: str
    names: dict[str, str]
    effect_entries: dict[str, str] | None
    flavor_text: dict[str, str] | None
    regular_pokemon: list[AbilityPokemonItem]
    hidden_pokemon: list[AbilityPokemonItem]

class PaginatedAbilityResponse (BaseModel):
    total: int
    limit: int
    offset: int
    items: list[AbilityListItem]