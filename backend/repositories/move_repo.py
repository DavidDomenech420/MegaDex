

from typing import Type

from certifi import where
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload, Session

from db.models.combat import Learnset, Machine, Move
from db.models.core import Game, Type
from db.models.pokemon import Pokemon


def list_moves_by_game(
    db:Session, 
    game: Game, 
    search: str | None = None, 
    type: str | None = None,
    damage_class: str | None = None,
    limit: int = 24,
    offset: int = 0,
) -> tuple[int, list[Move]]:
    generation_id = game.version_group.generation_id
    
    query = (
        select(Move)
        .where(Move.introduced_generation_id <= generation_id)
    )
    
    if type:
        query = query.join(Move.type).where(Type.slug == type)
    
    if damage_class:
        query = query.where(Move.damage_class == damage_class)
    
    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(
            Move.slug.ilike(pattern)
            | Move.names["es"].astext.ilike(pattern)
            | Move.names["en"].astext.ilike(pattern)
        )
        
    # Contamos el total de items para poder saber cuantas paginas hacer
    count_query = select(func.count()).select_from(query.subquery())
    total = db.scalar(count_query) or 0
    
    paginated_query = (
        query.options(
            joinedload(Move.type),
        )
        .order_by(Move.id.asc())
        .limit(limit)
        .offset(offset)
    )
    
    moves = list(db.scalars(paginated_query).unique().all())
    return total, moves

def get_move_detail_by_slug(
    db: Session,
    game: Game,
    move_slug: str
) -> tuple[Move | None, Machine | None]:
    generation_id = game.version_group.generation_id
    query = select(Move).options(
            joinedload(Move.type),
        ).where(
            Move.slug == move_slug,
            Move.introduced_generation_id <= generation_id
        )
        
    move = db.scalar(query)
    if move is None:
        return (None, None)
    
    query = select(Machine).where(Machine.move_id == move.id, Machine.version_group_id == game.version_group_id)
    machine = db.scalar(query)
    
    return (move, machine)

def get_move_learners_by_game(
    db: Session,
    game: Game,
    move_id: int
) -> list[Learnset]:
    query = (
        select(Learnset)
        .where(
            Learnset.move_id == move_id,
            Learnset.version_group_id == game.version_group_id
        )
        .options(
            joinedload(Learnset.pokemon).joinedload(Pokemon.species),
            joinedload(Learnset.pokemon).selectinload(Pokemon.game_data)
        )
        .order_by(Learnset.level_learned_at.asc(), Learnset.pokemon_id.asc())
    )
    
    return list(db.scalars(query).all())