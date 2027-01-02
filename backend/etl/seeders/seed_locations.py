from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from db.database import SessionLocal
from db.models.core import Game, VersionGroup
from db.models.location import Location, LocationArea, Region, WildEncounter
from db.models.pokemon import Pokemon
from etl.client import fetch_json
from etl.parsers import extract_bilingual, extract_id_from_url

def seed_region(session: Session, region_slug: str) -> list[dict[str, Any]]:
    region_data = fetch_json(f"https://pokeapi.co/api/v2/region/{region_slug}")
    region_id = region_data["id"]
    region_slug_pokeapi = region_data["name"]
    region_names = extract_bilingual(region_data["names"])
    
    existing = session.get(Region, region_id)
    if existing:
        existing.slug = region_slug_pokeapi
        existing.names = region_names
    else:
        region = Region(
            id=region_id,
            slug=region_slug_pokeapi,
            names=region_names
        )
        session.add(region)
    
    return region_data["locations"]

def seed_locations(session: Session, list_locations: list[dict[str, Any]], valid_pokemons_ids: set[int],game_id_by_pokeapi_slug: dict[str, int]):
    location_count: int = 0
    for location in list_locations:
        location_data = fetch_json(location["url"])
        
        location_id = location_data["id"]
        location_slug = location_data["name"]
        location_names = extract_bilingual(location_data["names"])
        region_id = extract_id_from_url(location_data["region"]["url"])
        
        existing = session.get(Location, location_id)
        if existing:
            existing.slug = location_slug
            existing.names = location_names
            existing.region_id = region_id
        else:
            location = Location(
                id=location_id,
                slug=location_slug,
                names=location_names,
                region_id=region_id
            )
            session.add(location)
        

        seed_location_areas(session, location_data["areas"], valid_pokemons_ids, game_id_by_pokeapi_slug)
        location_count += 1
        print(f"Se ha añadido la localización ({location_count} / {len(list_locations)})")
        session.commit()

def seed_location_areas(session: Session, list_location_areas: list[dict[str, Any]], valid_pokemons_ids: set[int], game_id_by_pokeapi_slug: dict[str, int]):
    area_count: int = 0
    for area in list_location_areas:
        area_data = fetch_json(area["url"])
        area_id = area_data["id"]
        area_slug = area_data["name"]
        area_names = extract_bilingual(area_data["names"])
        location_id = extract_id_from_url(area_data["location"]["url"])
        
        existing = session.get(LocationArea, area_id)
        if existing:
            existing.slug = area_slug
            existing.names = area_names
            existing.location_id = location_id
        else:
            area_obj = LocationArea(
                id=area_id,
                slug=area_slug,
                names=area_names,
                location_id=location_id
            )
            session.add(area_obj)
        
        seed_area_wild_encounters(session, area_data["pokemon_encounters"], valid_pokemons_ids, area_id, game_id_by_pokeapi_slug)
        area_count += 1
        print(f"Se ha añadido la area ({area_count}/{len(list_location_areas)})")
        session.flush()

def seed_area_wild_encounters(session: Session, wild_enc_list: list[dict[str, Any]], valid_pokemons_ids: set[int], location_area_id: int, game_id_by_pokeapi_slug: dict[str, int]):
    grouped: dict[tuple, dict] = {}
    encounters_count: int = 0
    for enc in wild_enc_list:
        pokemon_id = extract_id_from_url(enc["pokemon"]["url"])
        if pokemon_id not in valid_pokemons_ids:
            continue
        
        for game_detail in enc["version_details"]:
            game_id = game_id_by_pokeapi_slug.get(game_detail["version"]["name"])
            if game_id is None:
                continue
            
            for enc_details in game_detail["encounter_details"]:
                method = enc_details["method"]["name"]
                min_level = enc_details["min_level"]
                max_level = enc_details["max_level"]
                chance = enc_details["chance"]
                condition_values = [c["name"] for c in enc_details["condition_values"]]
                
                # Comprobamos si estos datos ya los hemos registrado, si es asi sumamos el chance y añadimos las condiciones
                key = (game_id, location_area_id, pokemon_id, method, tuple(sorted(condition_values)))
                
                if key not in grouped:
                    grouped[key] = {
                        "min_level": min_level,
                        "max_level": max_level,
                        "chance": chance,
                        "condition_values": set(condition_values)
                    }
                else:
                    entry = grouped[key]
                    entry["min_level"] = min(entry["min_level"], min_level)
                    entry["max_level"] = max(entry["max_level"], max_level)
                    entry["chance"] += chance
                    entry["condition_values"].update(condition_values)
    
    # Hacemos Upsert con todos los encuentros agrupados
    for (game_id, area_id, pokemon_id, method, _), data in grouped.items():
        sorted_conditions = sorted(data["condition_values"])
        existing = session.scalar(
            select(WildEncounter).where(
                WildEncounter.game_id == game_id,
                WildEncounter.location_area_id == area_id,
                WildEncounter.pokemon_id == pokemon_id,
                WildEncounter.method == method,
                WildEncounter.condition_values == sorted_conditions,
            )
        )
        
        if existing:
            existing.min_level = data["min_level"]
            existing.max_level = data["max_level"]
            existing.chance = data["chance"]
            existing.condition_values = sorted_conditions
        else:
            wild_encounter = WildEncounter(
                game_id=game_id,
                location_area_id=area_id,
                pokemon_id=pokemon_id,
                method=method,
                min_level=data["min_level"],
                max_level=data["max_level"],
                chance=data["chance"],
                condition_values=sorted_conditions
            )
            session.add(wild_encounter)
            
        encounters_count += 1
        print(f"Se ha añadido el encuentro ({encounters_count}/{len(grouped)})")

        if encounters_count % 10 == 0:
            session.flush()

def run() -> None:
    session = SessionLocal()
    try:
        locations_region = seed_region(session, "hoenn")
        session.flush()
        valid_pokemons_ids = set(session.scalars(select(Pokemon.id)).all())
        rows = session.execute(
            select(Game.pokeapi_slug, Game.id)
        ).all()
        game_id_by_pokeapi_slug = {pokeapi_slug: game_id for pokeapi_slug, game_id in rows}
        seed_locations(session, locations_region, valid_pokemons_ids, game_id_by_pokeapi_slug)
        
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
    
if __name__ == "__main__":
    run()