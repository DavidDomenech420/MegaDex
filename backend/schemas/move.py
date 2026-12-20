from typing import Literal

from pydantic import BaseModel

from schemas.pokemon import TypeRead


DamageClass = Literal["physical", "special", "status"]

class MoveListItem (BaseModel):
    id: int
    slug: str
    names: dict[str, str]
    type: TypeRead
    damage_class: DamageClass
    power: int | None
    accuracy: int | None
    pp: int | None
    priority: int

class PaginatedMoveResponse (BaseModel):
    total: int
    limit: int
    offset: int
    items: list[MoveListItem]

class MachineInfoRead (BaseModel):
    machine_number: str
    is_hm: bool
    
class MoveLearnerItem (BaseModel):
    id: int
    slug: str
    names: dict[str, str]
    sprite_url: str | None
    level_learned_at: int

class MoveDetailResponse (BaseModel):
    id: int
    slug: str
    names: dict[str, str]
    type: TypeRead
    damage_class: DamageClass
    power: int | None
    accuracy: int | None
    pp: int | None
    priority: int
    effect_entries: dict[str, str] | None
    machine: MachineInfoRead | None
    learners: dict[str, list[MoveLearnerItem]]
    