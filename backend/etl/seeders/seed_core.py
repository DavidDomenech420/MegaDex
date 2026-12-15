from operator import contains
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session
from db.database import SessionLocal
from db.models.core import Generation, Type, TypeEfficacy, VersionGroup, Game
from etl.client import fetch_json
from etl.parsers import extract_bilingual, extract_id_from_url

def seed_generations(session: Session) -> None:
    for gen_id in (1, 2, 3):
        data = fetch_json(f"https://pokeapi.co/api/v2/generation/{gen_id}")
        
        slug = data["name"]
        names = extract_bilingual(data["names"], "name")
        
        existing = session.get(Generation, gen_id)
        if existing:
            existing.slug = slug
            existing.names = names;
        else:
            session.add(Generation(id=gen_id, slug=slug, names=names))

def seed_emerald_game(session: Session) -> None:
    vg_data = fetch_json("https://pokeapi.co/api/v2/version-group/emerald")
    vg_id = vg_data["id"]
    vg_slug = vg_data["name"]
    existing = session.get(VersionGroup, vg_id)
    if existing:
        existing.slug = vg_slug
    else:
        session.add(VersionGroup(id=vg_id, slug=vg_slug, generation_id=3))
    
    session.flush()
    
    g_data = fetch_json("https://pokeapi.co/api/v2/version/emerald")
    g_id = g_data["id"]
    g_slug_pokeapi = g_data["name"]
    g_names = extract_bilingual(g_data["names"], "name")
    existing = session.get(Game, g_id)
    if existing:
        existing.pokeapi_slug = g_slug_pokeapi
        existing.names = g_names
        existing.version_group_id = vg_id
        existing.cover_url = None
    else:
        session.add(Game(id=g_id, slug="esmeralda", pokeapi_slug=g_slug_pokeapi, names=g_names, cover_url=None, version_group_id=vg_id))

def seed_types(session: Session) -> list[dict[str, Any]]:
    types_added: list[dict[str, Any]] = []
    
    for type_id in range(1, 19):
        type_data = fetch_json(f"https://pokeapi.co/api/v2/type/{type_id}")
        gen_id = extract_id_from_url(type_data["generation"]["url"])
        
        if gen_id > 3:
            continue
        
        type_slug = type_data["name"]
        type_names = extract_bilingual(type_data["names"], "name")
        
        existing = session.get(Type, type_id)
        if existing:
            existing.slug = type_slug
            existing.names = type_names
            existing.introduced_generation_id = gen_id
        else:
            session.add(Type(id=type_id, slug=type_slug, names=type_names, introduced_generation_id=gen_id))
        
        types_added.append(type_data)
    
    # Insercion del tipo ???
    unknown_type_data = fetch_json("https://pokeapi.co/api/v2/type/10001")
    gen_id = extract_id_from_url(unknown_type_data["generation"]["url"])
    type_slug = unknown_type_data["name"]
    type_names = extract_bilingual(unknown_type_data["names"], "name")
    
    existing = session.get(Type, 10001)
    if existing:
        existing.slug = type_slug
        existing.names = type_names
        existing.introduced_generation_id = gen_id
    else:
        session.add(Type(id=10001, slug=type_slug, names=type_names, introduced_generation_id=gen_id))
    
    types_added.append(unknown_type_data)
    
    # Insercion del tipo Movimiento Oscuro
    shadow_type_data = fetch_json("https://pokeapi.co/api/v2/type/10002")
    gen_id = extract_id_from_url(shadow_type_data["generation"]["url"])
    type_slug = shadow_type_data["name"]
    type_names = extract_bilingual(shadow_type_data["names"], "name")
    
    existing = session.get(Type, 10002)
    if existing:
        existing.slug = type_slug
        existing.names = type_names
        existing.introduced_generation_id = gen_id
    else:
        session.add(Type(id=10002, slug=type_slug, names=type_names, introduced_generation_id=gen_id))
    
    types_added.append(shadow_type_data)
        
    return types_added   

def seed_type_efficacies(session: Session, types_data: list[dict[str, Any]]) -> None:
    valid_type_ids = {t["id"] for t in types_data} # No tener en cuenta ids que no hemos registrado
    
    damage_bucket = (
        ("double_damage_to", 200),
        ("half_damage_to", 50),
        ("no_damage_to", 0),
    )
    
    for type_data in types_data:
        attacking_id = type_data["id"]
        
        # Pillamos las relaciones de daño actuales
        relations = type_data["damage_relations"]
        
        # Miramos las relaciones pasadas, si hay las recorremos y miramos la que nos interesa, al encontrar la primera que gen > 3 nos guardamos esa y salimos
        past_relations: list = type_data.get("past_damage_relations", [])
        
        for past_relation in past_relations:
            id_past_relation = extract_id_from_url(past_relation["generation"]["url"])
            if id_past_relation >= 3:
                relations = past_relation["damage_relations"]
                break
        
        for bucket_key, factor in damage_bucket:
            for target in relations[bucket_key]:
                defending_id = extract_id_from_url(target["url"])
                if contains(valid_type_ids, defending_id):
                    query = select(TypeEfficacy).where(
                        TypeEfficacy.generation_id == 3,
                        TypeEfficacy.attacking_type_id == attacking_id,
                        TypeEfficacy.defending_type_id == defending_id
                    )
                    
                    existing = session.scalar(query)
                    if existing:
                        existing.damage_factor = factor
                    else:
                        session.add(TypeEfficacy(
                            generation_id = 3,
                            attacking_type_id = attacking_id,
                            defending_type_id = defending_id,
                            damage_factor = factor
                        ))
        
        
    

def run() -> None:
    session = SessionLocal()
    try:
        seed_generations(session)
        session.flush()
        print("Se han cargado correctamente las 3 primeras generaciones")
        
        seed_emerald_game(session)
        session.flush()
        print("Se ha cargado correctamente el version-group y el game del juego Esmeralda")
        
        types_added = seed_types(session)
        session.flush()
        print(f"Se han cargado los tipos que estaban hasta la generacion 3. Tipos cargados: {len(types_added)}")
        seed_type_efficacies(session, types_added)
        session.flush()
        print("Se han cargado todas las relaciones de daño de los diferentes tipos")
        
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == "__main__":
    run()