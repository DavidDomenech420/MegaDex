from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.deps import get_db
from repositories import pokemon_repo
from schemas.pokemon import GameRead, TypeChartResponse, TypeRead

router = APIRouter(prefix="/games", tags=["Games"])

@router.get("", response_model=list[GameRead])
def list_games(db: Session = Depends(get_db)) -> list[GameRead]:
    games = pokemon_repo.list_games(db)
    
    return [
        GameRead(
            id=game.id,
            slug=game.slug,
            names=game.names,
            cover_url=game.cover_url,
            generation_id=game.version_group.generation_id,
            generation_names=game.version_group.generation.names
        )
        for game in games
    ]

@router.get("/{game_slug}/types", response_model=list[TypeRead])
def list_game_types(
    game_slug: str,
    db: Session = Depends(get_db)
) -> list[TypeRead]:
    game = pokemon_repo.get_game_by_slug(db, game_slug)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game '{game_slug}' not found",
        )
    
    generation_id = game.version_group.generation_id
    types, _ = pokemon_repo.get_generation_types_and_efficacies(db, generation_id)
    
    return [TypeRead.model_validate(t) for t in types]

@router.get("/{game_slug}/type-chart", response_model=TypeChartResponse)
def get_type_chart(game_slug: str, db: Session = Depends(get_db))-> TypeChartResponse:
    game = pokemon_repo.get_game_by_slug(db, game_slug)
    
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game '{game_slug}' not found",
        )
    
    generation_id = game.version_group.generation_id
    types, factor_map = pokemon_repo.get_generation_types_and_efficacies(db, generation_id)
    
    matrix: dict[str, dict[str, float]] = {}
    for atk in types:
        row: dict[str, float] = {}
        for dfn in types:
            raw_factor = factor_map.get((atk.id, dfn.id), 100)
            row[dfn.slug] = raw_factor/ 100.0
        
        matrix[atk.slug] = row
    
    return TypeChartResponse(types=types, matrix=matrix)