from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from db.database import SessionLocal
from db.models.combat import Machine
from db.models.item import Item, ItemCategory
from etl.client import fetch_json
from etl.parsers import clean_text, extract_bilingual, extract_id_from_url

def extract_item_description(raw_item: dict[str, Any], preferred_vg: str ="emerald") -> dict[str, str]:
    descriptions: dict[str, str] = {}
    # 1. Buscar descripciones técnicas (effect_entries)
    for entry in raw_item.get("effect_entries", []):
        lang = entry["language"]["name"]
        if lang in ("en", "es"):
            text = entry.get("short_effect") or entry.get("effect") or ""
            descriptions[lang] = text.strip()

    # 2. Si falta español, hacer fallback a flavor_text_entries
    if "es" not in descriptions or not descriptions["es"]:
        es_flavors = [
            f for f in raw_item.get("flavor_text_entries", [])
            if f["language"]["name"] == "es"
        ]
        # Priorizamos el version group objetivo si existe; si no, tomamos el primero disponible
        chosen = next(
            (f for f in es_flavors if f["version_group"]["name"] == preferred_vg),
            es_flavors[0] if es_flavors else None
        )
        if chosen:
            clean_desc = clean_text(chosen["text"])
            descriptions["es"] = clean_desc

    return descriptions

def extract_item_price(raw_item: dict[str, Any], preferred_vg: str ="emerald") -> int:
    purchase_price: int = 0
    for price in raw_item.get("prices", []):
        if not price["version_group"]["name"] == preferred_vg:
            continue
        purchase_price = price.get("purchase_price") or 0
        break
    return purchase_price

def seed_item_categories(session: Session):
    all_categories = fetch_json("https://pokeapi.co/api/v2/item-category?limit=100")["results"]
    
    for category in all_categories:
        item_cat_data = fetch_json(category["url"])
        id_item_cat = item_cat_data["id"]
        slug_item_cat = item_cat_data["name"]
        names_item_cat = extract_bilingual(item_cat_data["names"], "name")
        
        existing = session.get(ItemCategory, id_item_cat)
        if existing:
            existing.slug = slug_item_cat
            existing.names = names_item_cat
        else:
            item_category = ItemCategory(
                id=id_item_cat,
                slug=slug_item_cat,
                names=names_item_cat
            )
            session.add(item_category)
        print(f"Se ha añadido la categoria {id_item_cat}")

def seed_items(session: Session):
    all_items = fetch_json("https://pokeapi.co/api/v2/item?limit=2500")["results"]
    item_count = 0
    for item in all_items:
        item_data = fetch_json(item["url"])
        game_indices = item_data.get("game_indices", [])
        if not game_indices:
            continue
        item_introduced_gen_id = extract_id_from_url(game_indices[0]["generation"]["url"])
        # Nos aseguramos de añadir solo los items hasta la generacion 3
        if item_introduced_gen_id > 3:
            continue
        item_id = item_data["id"]
        item_slug = item_data["name"]
        item_names = extract_bilingual(item_data["names"], "name")
        item_cat_id = extract_id_from_url(item_data["category"]["url"])
        item_sprite_url = item_data["sprites"]["default"]
        item_effect_entries = extract_item_description(item_data)
        
        # TODO: Continuar teniendo en cuenta que en PokeAPI algunos prices no estan correctamente migrados
        item_purchase_price = extract_item_price(item_data)
        
        existing = session.get(Item, item_id)
        if existing:
            existing.slug = item_slug
            existing.names = item_names
            existing.sprite_url = item_sprite_url
            existing.effect_entries = item_effect_entries
            existing.cost = item_purchase_price
            existing.introduced_generation_id = item_introduced_gen_id
            existing.category_id = item_cat_id
        else:
            item = Item(
                id=item_id,
                slug=item_slug,
                names=item_names,
                category_id=item_cat_id,
                cost=item_purchase_price,
                sprite_url=item_sprite_url,
                effect_entries=item_effect_entries,
                introduced_generation_id=item_introduced_gen_id
            )
            session.add(item)
        item_count += 1
        if (item_count % 50 == 0):
            session.flush()
            print(f"Se han añadido por ahora {item_count} items")
    print(f"Se han añadido {item_count} items")
    
    
def link_machines_to_items(session: Session):
    rows = session.execute(
        select(Item.slug, Item.id)
        .join(ItemCategory, Item.category_id == ItemCategory.id)
        .where(ItemCategory.slug == "all-machines")
    )
    items_by_slug = {slug.upper(): item_id for slug, item_id in rows}
    
    # Traemos solo las machines que no tienen ningun id de item asignado
    unlinked_machines = session.scalars(
        select(Machine).where(Machine.item_id.is_(None))
    ).all()
    
    # Cruzamos en memoria
    linked_count = 0
    for machine in unlinked_machines:
        machine_number = machine.machine_number.strip()
        if machine_number in items_by_slug:
            machine.item_id = items_by_slug[machine_number]
            linked_count += 1
    
    print(f"Se han enlazado {linked_count} items con su machine")

def run() -> None:
    session = SessionLocal()
    try:
        seed_item_categories(session)
        session.flush()
        seed_items(session)
        session.flush()
        link_machines_to_items(session)
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
    
if __name__ == "__main__":
    run()