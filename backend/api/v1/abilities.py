

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.deps import get_db
from repositories import ability_repo, pokemon_repo
from schemas.ability import AbilityListItem, AbilityPokemonItem, PaginatedAbilityResponse


router = APIRouter(prefix="/games/{game_slug}/abilities", tags=["Abilities"])

@router.get("", response_model=PaginatedAbilityResponse)
def list_abilities(
    game_slug: str, 
    search: str | None = Query(default=None, min_length=1, description="Buscar por nombre o slug"),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
) -> PaginatedAbilityResponse:
    game = pokemon_repo.get_game_by_slug(db, game_slug)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game '{game_slug}' not found"
        )
    
    total, abilities = ability_repo.list_abilities_by_game(
        db,
        game,
        search,
        limit,
        offset
    )
    
    items: list[AbilityListItem] = []
    
    for ability in abilities:
        regular_pokemon: list[AbilityPokemonItem] = []
        hidden_pokemon: list[AbilityPokemonItem] = []
        
        # Por si un pokemon llega a tener la misma habilidad en el slot 1 y en el slot 2 y no haya duplicados
        seen_regular: set[int] = set()
        for pa in ability.pokemon_abilities:
            if pa.version_group_id != game.version_group_id:
                continue
            
            pokemon = pa.pokemon
            game_data = next(
                (gd for gd in pokemon.game_data if gd.game_id == game.id), None
            )
            sprite_url = game_data.sprites.get("front_default") if game_data and game_data.sprites else None
            
            item = AbilityPokemonItem(
                id= pokemon.id,
                slug=pokemon.slug,
                names=pokemon.species.names,
                sprite_url=sprite_url,
                slot=pa.slot
            )
            
            # Miramos si lo tenemos que guardar al array de habilidad oculta o normal
            if pa.is_hidden:
                hidden_pokemon.append(item)
            else:
                if pokemon.id not in seen_regular:
                    seen_regular.add(pokemon.id)
                    regular_pokemon.append(item)
        
        # Ordenamos las listas de los pokemon
        regular_pokemon.sort(key=lambda item: item.id)
        hidden_pokemon.sort(key=lambda item: item.id)
        
        items.append(
            AbilityListItem(
                id=ability.id,
                slug=ability.slug,
                names=ability.names,
                effect_entries=ability.effect_entries,
                flavor_text=ability.flavor_text,
                regular_pokemon=regular_pokemon,
                hidden_pokemon=hidden_pokemon
            )
        )
    
    return PaginatedAbilityResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=items
    )