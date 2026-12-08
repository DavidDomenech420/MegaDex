
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.deps import get_db
from repositories import pokemon_repo
from schemas.pokemon import PaginatedPokemonResponse, PokemonListItem, TypeRead


router = APIRouter(prefix="/games/{game_slug}/pokemon", tags=["Pokemon"])

@router.get("", response_model=PaginatedPokemonResponse)
def list_pokemon(
    game_slug: str, 
    search: str | None = Query(default=None, min_length=1, description="Buscar por nombre o slug"),
    type: str | None = Query(default=None, description="Filtrar por slug de tipo"),
    only_reg_dex: bool = Query(default=False, description="Solo pokedex regional"),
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
        type,
        only_reg_dex,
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
                types=[TypeRead.model_validate(pt.type) for pt in type_context]
            )
        )
    
    return PaginatedPokemonResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=items
    )