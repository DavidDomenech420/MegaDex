
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from db.database import SessionLocal
from db.models.combat import Ability, Learnset, Machine, Move
from db.models.core import VersionGroup
from db.models.pokemon import Pokemon, PokemonAbility
from etl.client import fetch_json
from etl.parsers import clean_text, extract_ability_flavor_text, extract_bilingual, extract_id_from_url

VALID_LEARN_METHOD = {"level-up", "machine", "tutor", "egg"}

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

def resolve_pokemon_abilities(raw_abilities: dict[str, Any], target_gen: int) -> list[dict[str, Any]]:
    """
    Aplica past_traits si el personaje cambió de rasgos en eras posteriores a target_era.
    """
    # Mapear por slot para poder sobrescribir fácilmente
    abilities_by_slot: dict[int, dict[str, Any]] = {
        t["slot"]: t for t in raw_abilities.get("abilities", [])
    }

    past_entries = sorted(
        raw_abilities.get("past_abilities", []),
        key=lambda p: extract_id_from_url(p["generation"]["url"]),
        reverse=True,
    )

    for past in past_entries:
        past_gen_id = extract_id_from_url(past["generation"]["url"])
        if past_gen_id >= target_gen:
            for t in past.get("abilities", []):
                if t["ability"] is None:
                    abilities_by_slot.pop(t["slot"], None)
                else:
                    abilities_by_slot[t["slot"]] = t

    return list(abilities_by_slot.values())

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
        
        if move_stats["type_id"] == 10002:
            continue
        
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

def seed_machines(session: Session, target_vg: str, valid_moves_ids: set[int]):
    # Codigo para buscar los items que son maquinas de movimientos
    _machines_codes = [f"tm{i:02d}" for i in range(1, 51)] + [f"hm{i:02d}" for i in range(1, 9)]
    
    for machine_code in _machines_codes:
        machines = fetch_json(f"https://pokeapi.co/api/v2/item/{machine_code}")
        # Miramos de solo pillar las maquinas que sean del version group que nos interesa
        vg_entry = next(
            (m for m in machines.get("machines", []) if m["version_group"]["name"] == target_vg),
            None
        )
        if not vg_entry:
            continue
        
        machine_data = fetch_json(vg_entry["machine"]["url"])
        move_id = extract_id_from_url(machine_data["move"]["url"])
        # Miramos que el movimiento que se aprende con la MT este dentro de valid_moves
        if move_id not in valid_moves_ids:
            continue
        machine_id = machine_data["id"]
        vg_id = extract_id_from_url(machine_data["version_group"]["url"])
        machine_number = machine_code.upper()
        is_hm = machine_code.startswith("hm")
        
        existing = session.get(Machine, machine_id)
        if existing:
            existing.move_id = move_id
            existing.version_group_id = vg_id
            existing.machine_number = machine_number
            existing.is_hm = is_hm
        else:
            machine_o = Machine(
                id= machine_id,
                version_group_id = vg_id,
                move_id = move_id,
                machine_number = machine_number,
                is_hm = is_hm
            )
            session.add(machine_o)
    
    session.flush()

def seed_pokemon_learnset_abilities(
    session: Session,
    vg_slug: str,
    valid_moves_ids: set[int],
    valid_abilities_ids: set[int],
) -> tuple[int, int]:
    vg = session.scalar(select(VersionGroup).where(VersionGroup.slug == vg_slug))
    if not vg:
        raise ValueError(f"Version group '{vg_slug}' not found")

    pokemons = session.scalars(select(Pokemon)).all()

    # Cargamos las entradas ya existentes para garantizar idempotencia
    existing_move_keys = set(
        session.execute(
            select(
                Learnset.pokemon_id,
                Learnset.move_id,
                Learnset.version_group_id,
                Learnset.learn_method,
                Learnset.level_learned_at,
            ).where(Learnset.version_group_id == vg.id)
        ).all()
    )

    abilities_count = 0
    learnset_count = 0

    for idx, pkmn in enumerate(pokemons, start=1):
        raw_pkmn = fetch_json(f"https://pokeapi.co/api/v2/pokemon/{pkmn.id}")

        # 1. Guardar Abilities
        resolved_abilities = resolve_pokemon_abilities(raw_pkmn, vg.generation_id)
        for ability in resolved_abilities:
            if vg.generation_id < 5 and ability["is_hidden"]:
                continue

            ability_id = extract_id_from_url(ability["ability"]["url"])
            if ability_id not in valid_abilities_ids:
                continue

            slot = ability["slot"]
            existing_ability = session.scalar(
                select(PokemonAbility).where(
                    PokemonAbility.pokemon_id == pkmn.id,
                    PokemonAbility.version_group_id == vg.id,
                    PokemonAbility.slot == slot,
                )
            )
            if existing_ability:
                existing_ability.ability_id = ability_id
                existing_ability.is_hidden = ability["is_hidden"]
            else:
                session.add(
                    PokemonAbility(
                        pokemon_id=pkmn.id,
                        version_group_id=vg.id,
                        ability_id=ability_id,
                        slot=slot,
                        is_hidden=ability["is_hidden"],
                    )
                )
            abilities_count += 1

        # 2. Guardar Learnsets
        for move_entry in raw_pkmn.get("moves", []):
            move_id = extract_id_from_url(move_entry["move"]["url"])
            if move_id not in valid_moves_ids:
                continue

            for detail in move_entry.get("version_group_details", []):
                if detail["version_group"]["name"] != vg_slug:
                    continue

                method = detail["move_learn_method"]["name"]
                if method not in VALID_LEARN_METHOD:
                    continue

                level = detail["level_learned_at"]
                key = (pkmn.id, move_id, vg.id, method, level)
                if key in existing_move_keys:
                    continue

                existing_move_keys.add(key)
                session.add(
                    Learnset(
                        pokemon_id=pkmn.id,
                        move_id=move_id,
                        version_group_id=vg.id,
                        learn_method=method,
                        level_learned_at=level,
                    )
                )
                learnset_count += 1

        if idx % 25 == 0:
            session.flush()
            print(f"Procesados {idx}/{len(pokemons)} pokemons...")

    session.flush()
    return abilities_count, learnset_count
        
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
        
        seed_machines(session, "emerald", move_ids)
        print(f"Se han guardado bien las maquinas de movimientos")
        
        num_abilities, num_learnset = seed_pokemon_learnset_abilities(session, "emerald", move_ids, ability_ids)
        print(f"Se han asignado {num_abilities} habilidades a los pokemon.")
        print(f"Se han guardado {num_learnset} aprendizaje de movimientos a los pokemon.")
        
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == "__main__":
    run()