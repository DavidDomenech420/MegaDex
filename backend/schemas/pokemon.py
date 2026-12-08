from pydantic import BaseModel, ConfigDict

class TypeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    slug: str
    names: dict[str, str]

class PokemonListItem(BaseModel):
    id: int
    species_id: int
    slug: str
    names: dict[str, str]
    regional_dex_number: int | None
    sprite_url: str | None
    types: list[TypeRead]

class PaginatedPokemonResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[PokemonListItem]