from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.deps import get_db
from repositories import pokemon_repo
from schemas.pokemon import TypeRead

router = APIRouter(prefix="/games/{game_slug}", tags=["Games"])

@router.get("/types", response_model=list[TypeRead])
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