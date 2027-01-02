

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.deps import get_db
from repositories import item_repo, pokemon_repo
from schemas.item import ItemListItem, ItemLocationOut, PaginatedItemResponse


router = APIRouter(prefix="/games/{game_slug}/items", tags=["Items"])

@router.get("", response_model=PaginatedItemResponse)
def list_items(
    game_slug: str,
    category: str | None = Query(default=None, description="Filtrar por categoria"), 
    search: str | None = Query(default=None, min_length=1, description="Buscar por nombre o slug"),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
) -> PaginatedItemResponse:
    game = pokemon_repo.get_game_by_slug(db, game_slug)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game '{game_slug}' not found"
        )
    
    total, items = item_repo.list_items_by_game(
        db,
        game,
        category,
        search,
        limit,
        offset
    )
    
    result_items: list[ItemListItem] = []
    
    for item in items:
        item_locations: list[ItemLocationOut] = []
        
        for li in item.location_items:
            if li.game_id != game.id:
                continue
            
            item_locations.append(
                ItemLocationOut(
                    location_id=li.location.id,
                    location_slug=li.location.slug,
                    location_names=li.location.names,
                    how_to_get=li.how_to_get,
                    is_hidden=li.is_hidden
                )
            )
            
            
        # Ordenamos las listas de los pokemon
        item_locations.sort(key=lambda item: item.location_slug)
        
        result_items.append(
            ItemListItem(
                id=item.id,
                slug=item.slug,
                names=item.names,
                cost=item.cost,
                sprite_url=item.sprite_url,
                effect_entries=item.effect_entries,
                introduced_generation_id=item.introduced_generation_id,
                category_slug=item.category.slug,
                category_names=item.category.names,
                locations=item_locations
            )
        )
    
    return PaginatedItemResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=result_items
    )