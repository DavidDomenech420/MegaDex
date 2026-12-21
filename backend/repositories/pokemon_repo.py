
from sqlalchemy import asc, desc, func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from db.models.combat import Learnset, Machine, Move
from db.models.core import Game, Generation, Type, TypeEfficacy, VersionGroup
from db.models.pokemon import Evolution, Pokemon, PokemonAbility, PokemonGameData, PokemonSpecies, PokemonStats, PokemonType

def list_games(db: Session) -> list[Game]:
    query = (
        select(Game)
        .join(Game.version_group)
        .join(VersionGroup.generation)
        .options(
            joinedload(Game.version_group).joinedload(VersionGroup.generation)
        ).order_by(Generation.id.asc(), Game.id.asc())
    )
    
    return list(db.scalars(query).all())

def get_game_by_slug(db: Session, game_slug: str) -> Game | None:
    query = (
        select(Game)
        .options(joinedload(Game.version_group))
        .where(Game.slug == game_slug)
    )
    
    return db.scalar(query)

def list_pokemon_by_game(
    db:Session, 
    game: Game, 
    search: str | None = None, 
    types: list[str] | None = None, 
    only_reg_dex: bool = False, 
    sort_by: str = "dex_number", 
    order: str = "asc", 
    limit: int = 24, 
    offset: int = 0
) -> tuple[int, list[Pokemon]]:
    generation_id = game.version_group.generation_id
    
    # Consultamos uniendo Pokemon, PokemonSpecies y PokemonGameData
    query = (
        select(Pokemon)
        .join(PokemonSpecies, Pokemon.species_id == PokemonSpecies.id)
        .join(
            PokemonGameData, (PokemonGameData.pokemon_id == Pokemon.id) & (PokemonGameData.game_id == game.id)
        )
        .join(PokemonStats, (PokemonStats.generation_id == generation_id) & (PokemonStats.pokemon_id == Pokemon.id))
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
    if types:
        for type_slug in set(types):
            query = query.where(
                Pokemon.types.any(
                    (PokemonType.generation_id == generation_id)
                    & (PokemonType.type.has(Type.slug == type_slug))
                )
            )
    
    # Ordenacion si estamos mirando solo al dex regional o la nacional
    dex_number = (
        PokemonGameData.regional_dex_number
        if only_reg_dex else Pokemon.species_id
    )
    
    SORT_COLUMN_MAP = {
        "dex_number": dex_number,
        "hp": PokemonStats.hp,
        "attack": PokemonStats.attack,
        "defense": PokemonStats.defense,
        "special_attack": PokemonStats.special_attack,
        "special_defense": PokemonStats.special_defense,
        "speed": PokemonStats.speed,
    }
    
    if only_reg_dex:
        query = query.where(PokemonGameData.regional_dex_number.is_not(None))
    
    target_col = SORT_COLUMN_MAP[sort_by]
    primary_order = desc(target_col) if order == "desc" else asc(target_col)
    
    query = query.order_by(primary_order, Pokemon.species_id)
        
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

def get_pokemon_detail_by_slug(db: Session, game: Game, pokemon_slug: str) -> Pokemon | None:
    query = select(Pokemon).options(
        joinedload(Pokemon.species),
        selectinload(Pokemon.game_data),
        selectinload(Pokemon.types).joinedload(PokemonType.type),
        selectinload(Pokemon.abilities).joinedload(PokemonAbility.ability)
    ).where(
        Pokemon.slug == pokemon_slug,
        PokemonGameData.game_id == game.id
    )
    
    return db.scalar(query)

def get_generation_types_and_efficacies(db: Session, generation_id: int) -> tuple[list[Type], dict[tuple[int, int], int]]:
    types_query = select(Type).where(
        Type.introduced_generation_id <= generation_id,
        Type.id < 10000
    ).order_by(Type.id.asc())
    
    types = list(db.scalars(types_query).all())
    
    efficacies_query = select(TypeEfficacy).where(
        TypeEfficacy.generation_id == generation_id
    )
    
    efficacies = db.scalars(efficacies_query).all()
    factor_map: dict[tuple[int, int], int] = {
        (eff.attacking_type_id, eff.defending_type_id): eff.damage_factor
        for eff in efficacies
    }
    return types, factor_map

def get_species_evolution_chain(db: Session, evolution_chain_id: int, generation_id: int) -> list[Evolution]:
    query = select(Evolution).join(
        PokemonSpecies, 
        Evolution.from_species_id == PokemonSpecies.id
    ).options(
        joinedload(Evolution.from_species),
        selectinload(Evolution.to_species)
    ).where(
        Evolution.min_generation_id <= generation_id,
        PokemonSpecies.evolution_chain_id == evolution_chain_id
    )
    
    return db.scalars(query)

def get_pokemon_learnset_by_game(db: Session, game: Game, pokemon_id: int) -> list[Learnset]:
    query = (
        select(Learnset)
        .where(Learnset.pokemon_id == pokemon_id, Learnset.version_group_id == game.version_group_id)
        .options(
            joinedload(Learnset.move).joinedload(Move.type)
        )
        .order_by(Learnset.level_learned_at.asc(), Learnset.move_id.asc())
    )
    
    return list(db.scalars(query).all())

def get_machines_map_by_vg(db:Session, vg_id: int) -> dict[int, str]:
    query = select(Machine.move_id, Machine.machine_number).where(Machine.version_group_id == vg_id)
    
    rows = db.execute(query).all()
    
    return {move_id: machine_number for move_id, machine_number in rows}