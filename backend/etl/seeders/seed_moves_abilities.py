
from typing import Any

from sqlalchemy.orm import Session

from db.database import SessionLocal
from db.models.combat import Ability, Move
from etl.client import fetch_json
from etl.parsers import clean_text, extract_ability_flavor_text, extract_bilingual, extract_id_from_url

def build_version_group_gen_map() -> dict[str, int]:
    vg_gen :dict[str, int] = {}
    for gen_id in range(1, 9 + 1):
        generation_data = fetch_json(f"https://pokeapi.co/api/v2/generation/{gen_id}")
        for vg_data in generation_data["version_groups"]:
            vg_gen[vg_data["name"]] = extract_id_from_url(vg_data["url"])
    
    return vg_gen

def extract_move_ability_description(raw_move_ability: dict[str, Any], preferred_vg: str ="emerald") -> dict[str, str]:
    descriptions: dict[str, str] = {}
    chance = raw_move_ability.get("effect_chance")
    # 1. Buscar descripciones técnicas (effect_entries)
    for entry in raw_move_ability.get("effect_entries", []):
        lang = entry["language"]["name"]
        if lang in ("en", "es"):
            text = entry.get("short_effect") or entry.get("effect") or ""
            if chance is not None:
                text = text.replace("$effect_chance", str(chance))
            descriptions[lang] = text.strip()

    # 2. Si falta español, hacer fallback a flavor_text_entries
    if "es" not in descriptions or not descriptions["es"]:
        es_flavors = [
            f for f in raw_move_ability.get("flavor_text_entries", [])
            if f["language"]["name"] == "es"
        ]
        # Priorizamos el version group objetivo si existe; si no, tomamos el primero disponible
        chosen = next(
            (f for f in es_flavors if f["version_group"]["name"] == preferred_vg),
            es_flavors[0] if es_flavors else None
        )
        if chosen:
            clean_desc = clean_text(chosen["flavor_text"])
            descriptions["es"] = clean_desc

    return descriptions

def resolve_move_stats_at_vg(raw_move: dict[str, Any], target_vg: str, vg_to_gen: dict[str, int]) -> dict[str, Any]:
    accuracy = raw_move["accuracy"]
    power = raw_move["power"]
    pp = raw_move["pp"]
    type_id = extract_id_from_url(raw_move["type"]["url"])
    # Hay que poner el effect entries aqui??
    
    # Pillamos el id del version group que estamos actualmente
    vg_id = vg_to_gen.get(target_vg)
    
    # Ordenamos de mas a menos segun el version group 
    past_values = sorted(
        raw_move.get("past_values", []),
        key=lambda p: extract_id_from_url(p["version_group"]["url"]),
        reverse=True,
    )
    # Miramos los valores de past_values
    for past_value in past_values:
        # Miramos si el vg del past_value es mayor al vg objetivo, si es asi actualizamos los valores que no sean null
        past_vg_id = extract_id_from_url(past_value["version_group"]["url"])
        if past_vg_id >= vg_id:
            if past_value["accuracy"] is not None:
                accuracy = past_value["accuracy"]
            if past_value["power"] is not None:
                power = past_value["power"]
            if past_value["pp"] is not None:
                pp = past_value["pp"]
            if past_value["type"] is not None:
                type_id = extract_id_from_url(past_value["type"]["url"])

    return {
        "accuracy": accuracy,
        "power": power,
        "pp": pp,
        "type_id": type_id,
    }

def seed_moves(session: Session, moves: list[dict[str, Any]]) -> set[int]:
    vg_gen_map = build_version_group_gen_map()
    move_lodaded_ids: set[int] = set()
    
    for move_ref in moves:
        move_data = fetch_json(move_ref["url"])
        move_id = move_data["id"]
        move_slug = move_data["name"]
        move_names = extract_bilingual(move_data["names"])
        effect_entries = extract_move_ability_description(move_data)
        priority = move_data["priority"]
        # Saldria solo con el slug, esta bien o mejor modificarlo para poder tener el nombre traducido
        damage_class = move_data["damage_class"]["name"]
        introduced_generation_id = extract_id_from_url(move_data["generation"]["url"])
        move_stats = resolve_move_stats_at_vg(move_data, "emerald", vg_gen_map)
        
        existing = session.get(Move, move_id)
        if existing:
           existing.slug = move_slug
           existing.names = move_names
           existing.effect_entries = effect_entries
           existing.priority = priority
           existing.damage_class = damage_class
           existing.introduced_generation_id = introduced_generation_id
           existing.accuracy = move_stats["accuracy"]
           existing.power = move_stats["power"]
           existing.type_id = move_stats["type_id"]
           existing.pp = move_stats["pp"]
        else:
            move = Move(
                id = move_id,
                slug = move_slug,
                names = move_names,
                effect_entries = effect_entries,
                priority = priority,
                damage_class = damage_class,
                introduced_generation_id = introduced_generation_id,
                accuracy = move_stats["accuracy"],
                power = move_stats["power"],
                type_id = move_stats["type_id"],
                pp = move_stats["pp"]
            )
            session.add(move)
        
        move_lodaded_ids.add(move_id)
        
        if len(move_lodaded_ids) % 50 == 0:
            session.flush()
            print(f"Procesados {len(move_lodaded_ids)} movimientos...")
    
    session.flush()
    return move_lodaded_ids

def seed_abilities(session: Session, abilities: list[dict[str, Any]]) -> set[int]:
    abilities_loaded_ids: set[int] = set()
    for ability_ref in abilities:
        ability_data = fetch_json(ability_ref["url"])
        if not ability_data.get("is_main_series", True):
            continue
        ability_id = ability_data["id"]
        ability_slug = ability_data["name"]
        ability_names = extract_bilingual(ability_data["names"])
        ability_effect_entries = extract_move_ability_description(ability_data)
        ability_flavor_text = extract_ability_flavor_text(ability_data["flavor_text_entries"], "emerald")
        ability_introduced_gen_id = extract_id_from_url(ability_data["generation"]["url"])
        existing = session.get(Ability, ability_id)
        if existing:
            existing.slug = ability_slug
            existing.names = ability_names
            existing.effect_entries = ability_effect_entries
            existing.flavor_text = ability_flavor_text
            existing.introduced_generation_id = ability_introduced_gen_id
        else:
            ability = Ability(
                id = ability_id,
                slug = ability_slug,
                names = ability_names,
                effect_entries = ability_effect_entries,
                flavor_text = ability_flavor_text,
                introduced_generation_id = ability_introduced_gen_id
            )
            session.add(ability)
        
        abilities_loaded_ids.add(ability_id)
                
        if len(abilities_loaded_ids) % 50 == 0:
            session.flush()
            print(f"Procesados {len(abilities_loaded_ids)} habilidades...")
    
    session.flush()
    return abilities_loaded_ids

def run(max_gen: int = 3) -> None:
    session = SessionLocal()
    list_moves: list[dict[str, Any]] = []
    list_abilities: list[dict[str, Any]] = []
    try:
        for gen_id in range(1, max_gen + 1):
            gen_data = fetch_json(f"https://pokeapi.co/api/v2/generation/{gen_id}")
            moves_added_gen = gen_data["moves"]
            list_moves.extend(moves_added_gen)
            abilities_added_gen = gen_data["abilities"]
            list_abilities.extend(abilities_added_gen)
        
        move_ids = seed_moves(session, list_moves)
        print(f"Se han guardado {len(move_ids)} movimientos.")
        ability_ids = seed_abilities(session, list_abilities)
        print(f"Se han guardado {len(ability_ids)} habilidades.")
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == "__main__":
    run()