from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

DamageClass = Literal["physical", "special", "status"]
PokemonSortField = Literal["dex_number", "hp", "attack", "defense", "special_attack", "special_defense", "speed"]
SortOrder = Literal["asc", "desc"]

class TypeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    slug: str
    names: dict[str, str]

class GameRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    slug: str
    names: dict[str, str]
    cover_url: str | None
    generation_id: int
    generation_names: dict[str, str]
    
class PokemonStatsRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    hp: int
    attack: int
    defense: int
    special_attack: int
    special_defense: int
    speed: int


class PokemonListItem(BaseModel):
    id: int
    species_id: int
    slug: str
    names: dict[str, str]
    regional_dex_number: int | None
    sprite_url: str | None
    types: list[TypeRead]
    stats: PokemonStatsRead

class PaginatedPokemonResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[PokemonListItem]


class EvolutionStepRead(BaseModel):
    from_species_id: int
    from_slug: str
    from_names: dict[str, str]
    to_species_id: int
    to_slug: str
    to_names: dict[str, str]
    trigger: str
    conditions: dict[str, Any]
    
class TypeEffectivenessItem(BaseModel):
    type: TypeRead
    multiplier: float
    
class PokemonAbilityItem (BaseModel):
    id: int
    slug: str
    names: dict[str, str]
    slot: int
    is_hidden: bool    

class PokemonMoveItem (BaseModel):
    id: int
    slug: str
    names: dict[str, str]
    type: TypeRead
    damage_class:DamageClass
    level_learned_at: int
    machine_number: str | None

class PokemonDetailResponse(BaseModel):
    id: int
    species_id: int
    slug: str
    names: dict[str, str]
    is_legendary: bool
    is_mythical: bool
    height: float
    weight: float
    regional_dex_number: int | None
    abilities: list[PokemonAbilityItem]
    flavor_text: dict[str, str] | None
    sprites: dict[str, str | None] | None
    types: list[TypeRead]
    stats: PokemonStatsRead
    defensive_matchups: list[TypeEffectivenessItem]
    evolutions: list[EvolutionStepRead]

class PokemonMoveResponse (BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    
    level_up: list[PokemonMoveItem] = Field(default_factory=list, alias="level-up")
    machine: list[PokemonMoveItem] = Field(default_factory=list)
    tutor: list[PokemonMoveItem] = Field(default_factory=list)
    egg: list[PokemonMoveItem] = Field(default_factory=list)
    
class TypeChartResponse (BaseModel):
    types: list[TypeRead]
    
    # attck_id -> def_id, mult
    matrix: dict[str, dict[str, float]]