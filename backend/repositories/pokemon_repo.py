
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from db.models.core import Game, Type, VersionGroup
from db.models.pokemon import Pokemon, PokemonGameData, PokemonSpecies, PokemonType

def get_game_by_slug(db: Session, game_slug: str) -> Game | None:
    query = (
        select(Game)
        .options(joinedload(Game.version_group))
        .where(Game.slug == game_slug)
    )
    
    return db.scalar(query)

def list_pokemon_by_game(db:Session, game: Game, search: str | None = None, type_slug: str | None = None, only_reg_dex: bool = False, limit: int = 24, offset: int = 0) -> tuple[int, list[Pokemon]]:
    generation_id = game.version_group.generation_id
    
    # Consultamos uniendo Pokemon, PokemonSpecies y PokemonGameData
    query = (
        select(Pokemon)
        .join(PokemonSpecies, Pokemon.species_id == PokemonSpecies.id)
        .join(
            PokemonGameData, (PokemonGameData.pokemon_id == Pokemon.id) & (PokemonGameData.game_id == game.id)
        )
        .where(Pokemon.is_default.is_(True))
    )
    
    # Filtro de busqueda en slug o dentro de JSONB
    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(
            Pokemon.slug.ilike(pattern)
            | PokemonSpecies.names["es"].astext.ilike(pattern)
            | PokemonSpecies.names["en"].astext.ilike(pattern)
        )
    
    # Filtro por relacion M:N
    if type_slug:
        query = query.where(
            Pokemon.types.any(
                (PokemonType.generation_id == generation_id)
                & (PokemonType.type.has(Type.slug == type_slug))
            )
        )
    
    # Ordenacion si estamos mirando solo al dex regional o la nacional
    if only_reg_dex:
        query = query.where(PokemonGameData.regional_dex_number.is_not(None))
        query = query.order_by(PokemonGameData.regional_dex_number.asc())
    else:
        query = query.order_by(PokemonSpecies.id.asc())
        
    # Contamos el total de items para poder saber cuantas paginas hacer
    count_query = select(func.count()).select_from(query.subquery())
    total = db.scalar(count_query) or 0
    
    paginated_query = (
        query.options(
            joinedload(Pokemon.species),
            selectinload(Pokemon.game_data),
            selectinload(Pokemon.types).joinedload(PokemonType.type)
        )
        .limit(limit)
        .offset(offset)
    )
    
    pokemon = list(db.scalars(paginated_query).unique().all())
    return total, pokemon