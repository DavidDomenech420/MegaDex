from typing import Any
from sqlalchemy.orm import Session
from sqlalchemy import select, delete

from db.database import SessionLocal
from db.models import pokemon
from db.models.pokemon import Evolution, Pokemon, PokemonGameData, PokemonSpecies, PokemonStats, PokemonType
from etl.client import fetch_json
from etl.parsers import extract_game_flavor_text, extract_id_from_url, extract_bilingual


def import_species(session: Session, species_data: dict[str, Any]) -> None:
    species_id = species_data["id"]
    slug = species_data["name"]
    names = extract_bilingual(species_data["names"], "name")
    introduced_in_generation = extract_id_from_url(species_data["generation"]["url"])
    is_legendary = species_data["is_legendary"]
    is_mythical = species_data["is_mythical"]
    evolution_chain_id = extract_id_from_url(species_data["evolution_chain"]["url"])

    existing = session.get(PokemonSpecies, species_id)
    if existing:
        existing.slug = slug
        existing.names = names
        existing.introduced_generation_id = introduced_in_generation
        existing.is_legendary = is_legendary
        existing.is_mythical = is_mythical
        existing.evolution_chain_id = evolution_chain_id
    else:
        species = PokemonSpecies(
            id=species_id,
            slug=slug,
            names=names,
            introduced_generation_id=introduced_in_generation,
            is_legendary=is_legendary,
            is_mythical=is_mythical,
            evolution_chain_id=evolution_chain_id
        )
        session.add(species)

def import_variety(session: Session, species_data: dict[str, Any]) -> None:
    varieties_exclude = ["-mega", "-gmax", "-alola", "-galar", "-hisui", "-paldea"]
    varieties_data = species_data["varieties"]
    for variety_data in varieties_data:
        name = variety_data["pokemon"]["name"]
        if any(suffix in name for suffix in varieties_exclude):
            continue
        pokemon_data = fetch_json(variety_data["pokemon"]["url"])
        pokemon_id = pokemon_data["id"]
        slug = pokemon_data["name"]
        species_id = species_data["id"]
        is_default = pokemon_data["is_default"]
        height = pokemon_data["height"]
        weight = pokemon_data["weight"]
        
        existing = session.get(Pokemon, pokemon_id)
        if existing:
            existing.slug = slug
            existing.species_id = species_id
            existing.is_default = is_default
            existing.height = height
            existing.weight = weight
        else:
            variety = Pokemon(
                id = pokemon_id,
                slug = slug,
                species_id = species_id,
                is_default = is_default,
                height = height,
                weight = weight
            )
            session.add(variety)
        session.flush()
        import_pokemon_stats(session, pokemon_data)
        import_pokemon_types(session, pokemon_data)
        import_pokemon_game_data(session, species_data, pokemon_data)
    print(f"Se han importado las stats del pokemon")

def import_pokemon_stats(session: Session, variety_data: dict[str, Any]) -> None:
    stats_map = {
        entry["stat"]["name"] : entry["base_stat"]
        for entry in variety_data["stats"]
    }
    # Miramos si existen past_stats, recorremos para ver si hay alguna que sea >= 3, si es asi sobrescribimos el stat pasado
    pasts_stats = sorted(
        variety_data.get("past_stats", []),
        key=lambda p: extract_id_from_url(p["generation"]["url"]),
        reverse=True,
    )
    for past_stats in pasts_stats:
        if extract_id_from_url(past_stats["generation"]["url"]) >= 3:
            for stat in past_stats["stats"]:
                stats_map[stat["stat"]["name"]] = stat["base_stat"]
    
    # Hacemos la consulta para comprovar si ya estan las estadisticas de la variantes guardadas y se tienen que actualizar o si no estan insertar
    query = select(PokemonStats).where(
        PokemonStats.pokemon_id == variety_data["id"],
        PokemonStats.generation_id == 3
    )
    existing = session.scalar(query)
    if existing:
        existing.hp = stats_map["hp"]
        existing.attack = stats_map["attack"]
        existing.special_attack = stats_map["special-attack"]
        existing.defense = stats_map["defense"]
        existing.special_defense = stats_map["special-defense"]
        existing.speed = stats_map["speed"]
    else:
        stats = PokemonStats(
            pokemon_id = variety_data["id"],
            generation_id = 3,
            hp = stats_map["hp"],
            attack = stats_map["attack"],
            special_attack = stats_map["special-attack"],
            defense = stats_map["defense"],
            special_defense = stats_map["special-defense"],
            speed = stats_map["speed"],
        )
        
        session.add(stats)
    session.flush()
    
def import_pokemon_types(session: Session, variety_data: dict [str, Any]) -> None:
    types = variety_data.get("types", [])
    # Miramos si existen past_types, recorremos para ver si hay alguna que sea >= 3, si es asi sobrescribimos el type pasado
    pasts_types = sorted(
        variety_data.get("past_types", []),
        key=lambda p: extract_id_from_url(p["generation"]["url"]),
        reverse=True,
    )
    for past_types in pasts_types:
        if extract_id_from_url(past_types["generation"]["url"]) >= 3:
            types = past_types.get("types", [])
    
    # Limpiamos en la base de datos la información del pokemon por si se ha quitado un tipo o se ha añadido uno
    session.execute(
        delete(PokemonType).where(
            PokemonType.pokemon_id == variety_data["id"],
            PokemonType.generation_id == 3
        )
    )
    
    # Recorremos los diferentes types para añadirlos a las bases de datos
    for type in types:
        slot = type["slot"]
        type_id = extract_id_from_url(type["type"]["url"])
        pkm_type = PokemonType(
            pokemon_id = variety_data["id"],
            generation_id = 3,
            slot = slot,
            type_id = type_id
        )
        
        session.add(pkm_type)
    
    session.flush()
    
def import_pokemon_game_data(session: Session, species_data: dict[str, Any], variety_data: dict[str, Any]) -> None:
    # Conseguimos el numero de la pokedex regional
    # TODO: Adaptar para que a futuro pille segun el juego seleccionado
    pokedex_numbers = species_data["pokedex_numbers"]
    pokedex_regional_id = None
    for entry in pokedex_numbers:
        if entry["pokedex"]["name"] == "hoenn":
            pokedex_regional_id = entry["entry_number"]

    # Conseguimos la descripcion de la pokedex
    flavor_text = extract_game_flavor_text(species_data["flavor_text_entries"], "emerald")

    # Conseguimos los sprites del pokemon esmeralda
    emerald_sprites = (
        variety_data.get("sprites", {})
        .get("generation-iii", {})
        .get("emerald", {})
    )
    
    sprites_group = {
        "front_default": emerald_sprites.get("front_default") or variety_data["sprites"].get("front_default"),
        "back_default": emerald_sprites.get("back_default") or variety_data["sprites"].get("back_default"),
        "front_shiny": emerald_sprites.get("front_shiny") or variety_data["sprites"].get("front_shiny"),
        "back_shiny": emerald_sprites.get("back_shiny") or variety_data["sprites"].get("back_shiny")
    }
    
    # Hacemos el upsert
    query = select(PokemonGameData).where(
        PokemonGameData.pokemon_id == variety_data["id"],
        PokemonGameData.game_id == 9
    )
    
    existing = session.scalar(query)
    if existing:
        existing.regional_dex_number == pokedex_regional_id
        existing.flavor_text == flavor_text
        existing.sprites == sprites_group
    else:
        pkmnGameData = PokemonGameData(
            pokemon_id = variety_data["id"],
            game_id = 9,
            regional_dex_number = pokedex_regional_id,
            flavor_text = flavor_text,
            sprites = sprites_group
        )
        session.add(pkmnGameData)
    session.flush()

def import_evolution_chain(session: Session, chain_id: int) -> None:
    evolution_data = fetch_json(f"https://pokeapi.co/api/v2/evolution-chain/{chain_id}/")
    walk_node(session, evolution_data["chain"])
    
def walk_node(session: Session, node: dict[str, Any]) -> None:
    # Si el pokemon no evoluciona a nada salimos
    if not node["evolves_to"]:
        return
    from_species_id = extract_id_from_url(node["species"]["url"])
    # Si el pokemon supera la 3era generación miramos si sus evoluciones ocurre lo mismo o hay algo 
    if from_species_id > 386:
        for next_node in node["evolves_to"]:
            walk_node(session, next_node)
            return
    
    for next_node in node["evolves_to"]:
        to_species_id = extract_id_from_url(next_node["species"]["url"])
        # Si el pokemon que evoluciona es superior a la 3a gen, nos saltamos la evolucion (Ej: eevees)
        if to_species_id > 386:
            continue
        
        # Conseguimos la generacion minima en la que existe, poniendo cual es superior si la generación de la evolucion o prevolucion
        from_species = session.get(PokemonSpecies, from_species_id)
        from_species_gen = from_species.introduced_generation_id
        to_species = session.get(PokemonSpecies, to_species_id)
        to_species_gen = to_species.introduced_generation_id
        min_gen_id = to_species_gen if to_species_gen > from_species_gen else from_species_gen
        
        raw_details = next_node["evolution_details"][0] if next_node.get("evolution_details") else {}
        trigger = raw_details["trigger"]["name"] if raw_details.get("trigger") else "other"
        candidate_conditions = {
            "min_level": raw_details.get("min_level"),
            "item": raw_details["item"]["name"] if raw_details.get("item") else None,
            "held_item": raw_details["held_item"]["name"] if raw_details.get("held_item") else None,
            "min_happiness": raw_details.get("min_happiness"),
            "min_beauty": raw_details.get("min_beauty"),
            "time_of_day": raw_details.get("time_of_day") or None,
            "known_move_type": raw_details["known_move_type"]["name"] if raw_details.get("known_move_type") else None,
        }
        # Devolveremos un {} en vez de None
        conditions = {k: v for k, v in candidate_conditions.items() if v is not None}
        
        query = select(Evolution).where(
            Evolution.from_species_id == from_species_id,
            Evolution.to_species_id == to_species_id
        )
        existing = session.scalar(query)
        if existing:
            existing.min_generation_id = min_gen_id
            existing.trigger = trigger
            existing.conditions = conditions
        else:
            evolution = Evolution(
                from_species_id = from_species_id,
                to_species_id = to_species_id,
                min_generation_id = min_gen_id,
                trigger = trigger,
                conditions = conditions
            )
            session.add(evolution)
        
        walk_node(session, next_node)
    
    

def run(max_species_id: int = 386) -> None:
    session = SessionLocal()
    processed_chains: set[int] = set()
    try:
        for species_id in range(1, max_species_id + 1):
            species_data = fetch_json(f"https://pokeapi.co/api/v2/pokemon-species/{species_id}")
            import_species(session, species_data)
            session.flush()
            
            import_variety(session, species_data)
            print(f"Variantes de pokemon con id {species_id} creadas")
            chain_id = extract_id_from_url(species_data["evolution_chain"]["url"])
            if not chain_id in processed_chains:
                processed_chains.add(chain_id)
        session.flush()
        print(f"Especies importadas correctamente (1..{max_species_id})")
        
        # Importamos las evoluciones de los pokemon
        for chain_id in processed_chains:
            import_evolution_chain(session, chain_id)
            print(f"Se han importado las lineas evolutivas de la cadena {chain_id}")
        
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == "__main__":
    run()