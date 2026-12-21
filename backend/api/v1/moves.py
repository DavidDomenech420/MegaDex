

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.deps import get_db
from repositories import move_repo, pokemon_repo
from schemas.move import DamageClass, MachineInfoRead, MoveLearnerItem, MoveListItem, PaginatedMoveResponse, MoveDetailResponse
from schemas.pokemon import TypeRead


router = APIRouter(prefix="/games/{game_slug}/moves", tags=["Moves"])

@router.get("", response_model=PaginatedMoveResponse)
def list_moves(
    game_slug: str, 
    search: str | None = Query(default=None, min_length=1, description="Buscar por nombre o slug"),
    type: str | None = Query(default=None, description="Filtrar por slug de tipo"),
    damage_class: DamageClass | None = Query(default=None, description="Filtrar por tipo de daño"),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
) -> PaginatedMoveResponse:
    game = pokemon_repo.get_game_by_slug(db, game_slug)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game '{game_slug}' not found"
        )
    
    total, moves = move_repo.list_moves_by_game(
        db,
        game,
        search,
        type,
        damage_class,
        limit,
        offset
    )
    
    items: list[MoveListItem] = []
    for move in moves:
        items.append(
            MoveListItem(
                id=move.id,
                slug=move.slug,
                names=move.names,
                type=TypeRead.model_validate(move.type),
                damage_class=move.damage_class,
                power=move.power,
                accuracy=move.accuracy,
                pp=move.pp,
                priority=move.priority
            )
        )
    
    return PaginatedMoveResponse(
        total=total,
        limit=limit,
        offset=offset,
        items=items
    )

@router.get("/{move_slug}", response_model=MoveDetailResponse)
def detail_move(
    game_slug: str, 
    move_slug: str, 
    db: Session = Depends(get_db)
) -> MoveDetailResponse:
    game = pokemon_repo.get_game_by_slug(db, game_slug)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game '{game_slug}' not found"
        )
    
    move, machine = move_repo.get_move_detail_by_slug(db, game, move_slug)
    if not move:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Move '{move_slug}' not found"
        )
    
    machine_info = None
    if machine:
        machine_info = MachineInfoRead(
            machine_number=machine.machine_number,
            is_hm=machine.is_hm
        )
    
    raw_learners = move_repo.get_move_learners_by_game(db, game, move.id)
    
    learn_method = {
        "level-up": [],
        "machine": [],
        "tutor": [],
        "egg": []
    }
    
    for entry in raw_learners:
        # Conseguimos los valores para construir el MoveLearnerItem
        game_data = next(
            (gd for gd in entry.pokemon.game_data if gd.game_id == game.id), None
        )
        sprite_url = game_data.sprites.get("front_default") if game_data and game_data.sprites else None
        
        learn_item = MoveLearnerItem(
            id=entry.pokemon_id,
            slug=entry.pokemon.slug,
            names=entry.pokemon.species.names,
            sprite_url=sprite_url,
            level_learned_at=entry.level_learned_at
        )
        
        # Nos aseguramos que el learn_method del entry este dentro del diccionario creado anteriormente
        if entry.learn_method in learn_method:
            learn_method[entry.learn_method].append(learn_item)
    
    # Ordenamos segun el metodo de aprendizaje como se vean los pokemon
    for mode in ("level-up", "machine", "tutor", "egg"):
        learn_method[mode].sort(key=lambda item: (item.id))
    
    return MoveDetailResponse(
        id=move.id,
        slug=move.slug,
        names=move.names,
        type=TypeRead.model_validate(move.type),
        damage_class=move.damage_class,
        power=move.power,
        accuracy=move.accuracy,
        pp=move.pp,
        priority=move.priority,
        effect_entries=move.effect_entries,
        machine=machine_info,
        learners=learn_method
    )