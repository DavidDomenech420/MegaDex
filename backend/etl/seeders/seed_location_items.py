import json

from sqlalchemy import select
from sqlalchemy.orm import Session
from pathlib import Path

from db.database import SessionLocal
from db.models.core import Game
from db.models.item import Item
from db.models.location import Location, LocationItem


DATA_FILE = Path(__file__).resolve().parent.parent.parent / "data" / "location_items.json"

def seed_location_items(session: Session):
    if not DATA_FILE.exists():
        print(f"[ERROR] No se encontró el archivo: {DATA_FILE}")
        return
    
    entries: list[dict] = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    
    # Cargamos mapas slug -> id en memoria
    game_id_by_slug = dict(
        session.execute(select(Game.pokeapi_slug, Game.id)).all()
    )
    location_id_by_slug = dict(
        session.execute(select(Location.slug, Location.id)).all()
    )
    item_id_by_slug = dict(
        session.execute(select(Item.slug, Item.id)).all()
    )
    
    created = 0
    updated = 0
    skipped = 0
    
    # Recorremos el JSON y resolvemos cada slug a su FK real
    for idx, entry in enumerate(entries, start=1):
        game_id = game_id_by_slug.get(entry["game"])
        location_id = location_id_by_slug.get(entry["location"])
        item_id = item_id_by_slug.get(entry["item"])
        
        if game_id is None or location_id is None or item_id is None:
            print(
                f"[AVISO] Fila {idx} omitida por slug inválido: "
                f"game={entry.get('game')}, location={entry.get('location')}, item={entry.get('item')}"
            )
            skipped += 1
            continue
        
        is_hidden = entry["is_hidden"]
        notes = entry.get("notes", {})
        
        # Upsert idempotente
        existing = session.scalar(
            select(LocationItem).where(
                LocationItem.game_id == game_id,
                LocationItem.location_id == location_id,
                LocationItem.item_id == item_id,
            )
        )
        
        if existing:
            existing.is_hidden = is_hidden
            existing.how_to_get = notes
            updated += 1
        else:
            location_item = LocationItem(
                game_id=game_id,
                location_id=location_id,
                item_id=item_id,
                is_hidden=is_hidden,
                how_to_get=notes
            )
            session.add(location_item)
            created += 1
    
    session.commit()
    print(f"LocationItem completado -> creados: {created}, actualizados: {updated}, omitidos: {skipped}")

def run() -> None:
    session = SessionLocal()
    try:
        seed_location_items(session)
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
    
if __name__ == "__main__":
    run()