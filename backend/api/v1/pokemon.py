
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.deps import get_db
from repositories import pokemon_repo
from schemas.pokemon import EvolutionStepRead, PaginatedPokemonResponse, PokemonAbilityItem, PokemonDetailResponse, PokemonListItem, PokemonMoveItem, PokemonMoveResponse, PokemonSortField, PokemonStatsRead, SortOrder, TypeEffectivenessItem, TypeRead
from services.type_calculator import compute_defensive_type_advantatge


router = APIRouter(prefix="/games/{game_slug}/pokemon", tags=["Pokemon"])

@router.get("", response_model=PaginatedPokemonResponse)
def list_pokemon(
    game_slug: str, 
    search: str | None = Query(default=None, min_length=1, description="Buscar por nombre o slug"),
    types: list[str] | None = Query(default=None, description="Filtrar por slug de tipo"),
    only_reg_dex: bool = Query(default=False, description="Solo pokedex regional"),
    sort_by: PokemonSortField = "dex_number",
    order: SortOrder = "asc",
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
) -> PaginatedPokemonResponse:
    game = pokemon_repo.get_game_by_slug(db, game_slug)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game '{game_slug}' not found"
        )
    
    total, pokemons = pokemon_repo.list_pokemon_by_game(
        db,
        game,
        search,
        types,
        only_reg_dex,
        sort_by,
        order,
        limit,
        offset
    )
    
    generation_id = game.version_group.generation_id
    items: list[PokemonListItem] = []
    
    for pokemon in pokemons:
        game_data = next(
            (gd for gd in pokemon.game_data if gd.game_id == game.id),
            None
        )
        
        # Filtramos y ordenamos los tipos de esta generacion
        type_context = sorted(
            (pt for pt in pokemon.types if pt.generation_id == generation_id),
            key=lambda pt: pt.slot
        )
        
        stats = next(
            (s for s in pokemon.stats if s.generation_id == generation_id),
            None
        )
        
        if not stats:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Stats from '{pokemon.slug}' not found"
            )
        
        items.append(
            PokemonListItem(
                id=pokemon.id,
                species_id=pokemon.species_id,
                slug=pokemon.slug,
                names=pokemon.species.names,
                regional_dex_number=game_data.regional_dex_number if game_data else None,
                sprite_url=(
                    game_data.sprites.get("front_default")
                    if game_data and game_data.sprites
                    else None
                ),
                types=[TypeRead.model_validate(pt.type) for pt in type_context],
                stats=PokemonStatsRead.model_validate(stats)
            )
        )
    
    return PaginatedPokemonResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=items
    )

@router.get("/{pokemon_slug}", response_model=PokemonDetailResponse)
def detail_pokemon(
    game_slug: str, 
    pokemon_slug: str, 
    db: Session = Depends(get_db)
)-> PokemonDetailResponse:
    game = pokemon_repo.get_game_by_slug(db, game_slug)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game '{game_slug}' not found"
        )
    
    pokemon = pokemon_repo.get_pokemon_detail_by_slug(db, game, pokemon_slug)
    if not pokemon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pokemon '{pokemon_slug}' not found"
        )
    
    generation_id = game.version_group.generation_id
    # Filtramos y ordenamos los tipos de esta generacion
    stats = next(
        (s for s in pokemon.stats if s.generation_id == generation_id),
        None
    )
    
    game_data = next(
        (gd for gd in pokemon.game_data if gd.game_id == game.id),
        None
    )
    
    type_context = sorted(
        (pt for pt in pokemon.types if pt.generation_id == generation_id),
        key=lambda pt: pt.slot
    )
    
    abilities: list[PokemonAbilityItem] = []
    for pa in pokemon.abilities:
        if pa.version_group_id != game.version_group_id:
            continue
        abilities.append(
            PokemonAbilityItem(
                id=pa.ability_id,
                slug=pa.ability.slug,
                names=pa.ability.names,
                slot=pa.slot,
                is_hidden=pa.is_hidden
            )
        )
    
    abilities.sort(key=lambda item:item.slot)
    
    all_types, factor_map = pokemon_repo.get_generation_types_and_efficacies(db, generation_id)
    defending_types_ids = [pt.type_id for pt in type_context]
    
    raw_matchups = compute_defensive_type_advantatge(
        all_types,
        defending_types_ids,
        factor_map
    )
    
    defensive_matchups = [
        TypeEffectivenessItem(
            type=TypeRead.model_validate(attacking_type),
            multiplier=multiplier
        )
        for attacking_type, multiplier in raw_matchups
    ]
    
    
    evolutions: list[EvolutionStepRead] = []
    if pokemon.species.evolution_chain_id:
        raw_evolutions = pokemon_repo.get_species_evolution_chain(db, pokemon.species.evolution_chain_id, generation_id)
        evolutions = [
            EvolutionStepRead(
                from_species_id=ev.from_species_id,
                from_slug=ev.from_species.slug,
                from_names=ev.from_species.names,
                to_species_id=ev.to_species_id,
                to_slug=ev.to_species.slug,
                to_names=ev.to_species.names,
                trigger=ev.trigger,
                conditions=ev.conditions
            )
            for ev in raw_evolutions
        ]
    
    if not stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Stats from '{pokemon_slug}' not found"
        )
    
    return PokemonDetailResponse(
        id=pokemon.id,
        species_id=pokemon.species_id,
        slug=pokemon.slug,
        names=pokemon.species.names,
        is_legendary=pokemon.species.is_legendary,
        is_mythical=pokemon.species.is_mythical,
        height=pokemon.height,
        weight=pokemon.weight,
        regional_dex_number=game_data.regional_dex_number,
        abilities=abilities,
        flavor_text=game_data.flavor_text,
        sprites=game_data.sprites,
        types=[TypeRead.model_validate(pt.type) for pt in type_context],
        stats=PokemonStatsRead.model_validate(stats),
        defensive_matchups=defensive_matchups,
        evolutions=evolutions
    )

@router.get("/{pokemon_slug}/moves", response_model=PokemonMoveResponse)
def list_pokemon_moves(
    game_slug: str,
    pokemon_slug: str,
    db: Session = Depends(get_db)
) -> PokemonMoveResponse:
    game = pokemon_repo.get_game_by_slug(db, game_slug)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game '{game_slug}' not found"
        )
    
    pokemon = pokemon_repo.get_pokemon_detail_by_slug(db, game, pokemon_slug)
    if not pokemon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pokemon '{pokemon_slug}' not found"
        )
    
    entries = pokemon_repo.get_pokemon_learnset_by_game(db, game, pokemon.id)
    machines_map = pokemon_repo.get_machines_map_by_vg(db, game.version_group_id)
    
    learn_method = {
        "level-up": [],
        "machine": [],
        "tutor": [],
        "egg": []
    }
    
    for entry in entries:
        if entry.learn_method not in learn_method:
            continue
        
        machine_number = None
        if entry.learn_method == "machine":
            machine_number = machines_map.get(entry.move_id)
        
        move = PokemonMoveItem(
            id=entry.move_id,
            slug=entry.move.slug,
            names=entry.move.names,
            type=TypeRead.model_validate(entry.move.type),
            damage_class=entry.move.damage_class,
            level_learned_at=entry.level_learned_at,
            machine_number=machine_number
        )
        
        learn_method[entry.learn_method].append(move)
    
    learn_method["level-up"].sort(key=lambda item: (item.level_learned_at, item.id))
    learn_method["machine"].sort(key=lambda item: (not (item.machine_number or "").startswith("TM"), item.id))
    for mode in ("tutor", "egg"):
        learn_method[mode].sort(key=lambda item: (item.id))
    
    return PokemonMoveResponse(
        **learn_method
    )