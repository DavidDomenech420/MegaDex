
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload, joinedload

from db.models.combat import Ability
from db.models.core import Game
from db.models.item import Item, ItemCategory
from db.models.location import LocationItem

def list_items_by_game(
    db: Session,
    game: Game,
    category: str = None,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0
) -> tuple[int, list[Item]]:
    generation_id = game.version_group.generation_id
        
    query = (
        select(Item)
        .join(Item.category)
        .where(Item.introduced_generation_id <= generation_id)
    )

    if category:
        query = query.where(ItemCategory.slug == category)
    
    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(
            Item.slug.ilike(pattern)
            | Item.names["es"].astext.ilike(pattern)
            | Item.names["en"].astext.ilike(pattern)
        )
        
    # Contamos el total de items para poder saber cuantas paginas hacer
    count_query = select(func.count()).select_from(query.subquery())
    total = db.scalar(count_query) or 0
    
    paginated_query = (
        query.options(
            joinedload(Item.category),
            selectinload(Item.location_items).joinedload(LocationItem.location)
        )
        .order_by(Item.id.asc())
        .limit(limit)
        .offset(offset)
    )
    
    items = list(db.scalars(paginated_query).unique().all())
    return total, items