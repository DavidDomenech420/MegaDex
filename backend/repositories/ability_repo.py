
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload, joinedload

from db.models.combat import Ability
from db.models.core import Game
from db.models.pokemon import Pokemon, PokemonAbility


def list_abilities_by_game(
    db: Session,
    game: Game,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0
) -> tuple[int, list[Ability]]:
    generation_id = game.version_group.generation_id
        
    query = (
        select(Ability)
        .where(Ability.introduced_generation_id <= generation_id)
    )

    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(
            Ability.slug.ilike(pattern)
            | Ability.names["es"].astext.ilike(pattern)
            | Ability.names["en"].astext.ilike(pattern)
        )
        
    # Contamos el total de items para poder saber cuantas paginas hacer
    count_query = select(func.count()).select_from(query.subquery())
    total = db.scalar(count_query) or 0
    
    paginated_query = (
        query.options(
            selectinload(Ability.pokemon_abilities).joinedload(PokemonAbility.pokemon).joinedload(Pokemon.species),
            selectinload(Ability.pokemon_abilities).joinedload(PokemonAbility.pokemon).joinedload(Pokemon.game_data)
        )
        .order_by(Ability.id.asc())
        .limit(limit)
        .offset(offset)
    )
    
    moves = list(db.scalars(paginated_query).unique().all())
    return total, moves