from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.deps import get_db
from repositories import pokemon_repo
from schemas.pokemon import GameRead, TypeRead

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