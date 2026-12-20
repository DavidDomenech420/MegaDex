from sqlalchemy import select

from db.models.core import Game, Generation, Type, TypeEfficacy, VersionGroup
from db.models.pokemon import (
    Evolution,
    Pokemon,
    PokemonGameData,
    PokemonSpecies,
    PokemonStats,
    PokemonType,
)
from etl.seeders import import_pokemon
from etl.seeders import seed_core


def _generation_data(gen_id):
    return {
        "name": f"generation-{gen_id}",
        "names": [
            {"language": {"name": "es"}, "name": f"Generacion {gen_id}"},
            {"language": {"name": "en"}, "name": f"Generation {gen_id}"},
        ],
    }


def _type_data(type_id, generation_id):
    names = [
        {"language": {"name": "es"}, "name": f"tipo-{type_id}"},
        {"language": {"name": "en"}, "name": f"type-{type_id}"},
    ]
    relations = {
        "double_damage_to": [],
        "half_damage_to": [],
        "no_damage_to": [],
    }
    if type_id == 8:
        relations["half_damage_to"] = [
            {"url": "https://pokeapi.co/api/v2/type/9/"}
        ]
    return {
        "id": type_id,
        "name": f"type-{type_id}",
        "names": names,
        "generation": {
            "url": f"https://pokeapi.co/api/v2/generation/{generation_id}/"
        },
        "damage_relations": relations,
        "past_damage_relations": [
            {
                "generation": {
                    "url": "https://pokeapi.co/api/v2/generation/3/"
                },
                "damage_relations": relations,
            }
        ] if type_id == 8 else [],
    }


def test_seed_core(db_session, monkeypatch):
    def fetch_json(url):
        if "/generation/" in url:
            gen_id = int(url.rstrip("/").split("/")[-1])
            return _generation_data(gen_id)
        if url.endswith("/version-group/emerald"):
            return {"id": 9, "name": "emerald"}
        if url.endswith("/version/emerald"):
            return {
                "id": 9,
                "name": "emerald",
                "names": [
                    {"language": {"name": "es"}, "name": "Esmeralda"},
                    {"language": {"name": "en"}, "name": "Emerald"},
                ],
            }
        if "/type/" in url:
            type_id = int(url.rstrip("/").split("/")[-1])
            generation_id = 6 if type_id == 18 else min(type_id, 3)
            return _type_data(type_id, generation_id)
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr(seed_core, "fetch_json", fetch_json)

    seed_core.seed_generations(db_session)
    seed_core.seed_emerald_game(db_session)
    types_data = seed_core.seed_types(db_session)
    seed_core.seed_type_efficacies(db_session, types_data)
    db_session.flush()

    assert [row.id for row in db_session.scalars(select(Generation).order_by(Generation.id))] == [1, 2, 3]
    emerald = db_session.get(Game, 9)
    assert emerald is not None
    assert emerald.slug == "esmeralda"
    assert db_session.get(VersionGroup, 9).slug == "emerald"
    all_type_ids = [
        row.id
        for row in db_session.scalars(select(Type).order_by(Type.id))
    ]
    assert [type_id for type_id in all_type_ids if type_id <= 17] == list(range(1, 18))

    efficacy = db_session.scalar(
        select(TypeEfficacy).where(
            TypeEfficacy.generation_id == 3,
            TypeEfficacy.attacking_type_id == 8,
            TypeEfficacy.defending_type_id == 9,
        )
    )
    assert efficacy is not None
    assert efficacy.damage_factor == 50

    seed_core.seed_generations(db_session)
    seed_core.seed_emerald_game(db_session)
    types_data = seed_core.seed_types(db_session)
    seed_core.seed_type_efficacies(db_session, types_data)
    db_session.commit()

    assert db_session.query(Generation).count() == 3
    assert db_session.query(VersionGroup).count() == 1
    assert db_session.query(Game).count() == 1
    assert db_session.query(Type).filter(Type.id <= 17).count() == 17
    assert db_session.query(TypeEfficacy).count() == 1


def _seed_import_context(db_session):
    for gen_id in (1, 2, 3):
        db_session.add(Generation(
            id=gen_id,
            slug=f"generation-{gen_id}",
            names={"es": f"Generacion {gen_id}", "en": f"Generation {gen_id}"},
        ))
    db_session.flush()
    db_session.add(VersionGroup(id=9, slug="emerald", generation_id=3))
    db_session.add(Game(
        id=9,
        slug="esmeralda",
        pokeapi_slug="emerald",
        names={"es": "Esmeralda", "en": "Emerald"},
        cover_url=None,
        version_group_id=9,
    ))
    for type_id in range(1, 18):
        db_session.add(Type(
            id=type_id,
            slug=f"type-{type_id}",
            names={"es": f"tipo-{type_id}", "en": f"type-{type_id}"},
            introduced_generation_id=1,
        ))
    db_session.flush()


def _species_data(species_id, name, variety_names, chain_id=1):
    variety_names = variety_names or [name]
    pokedex_numbers = [{"pokedex": {"name": "hoenn"}, "entry_number": species_id}]
    if species_id == 35:
        pokedex_numbers = [{"pokedex": {"name": "national"}, "entry_number": 35}]
    return {
        "id": species_id,
        "name": name,
        "names": [
            {"language": {"name": "es"}, "name": name},
            {"language": {"name": "en"}, "name": name},
        ],
        "generation": {"url": f"https://pokeapi.co/api/v2/generation/{1 if species_id < 151 else 2}/"},
        "is_legendary": False,
        "is_mythical": False,
        "evolution_chain": {"url": f"https://pokeapi.co/api/v2/evolution-chain/{chain_id}/"},
        "varieties": [
            {"pokemon": {"name": variety_name, "url": f"https://pokeapi.co/api/v2/pokemon/{variety_name}/"}}
            for variety_name in variety_names
        ],
        "pokedex_numbers": pokedex_numbers,
        "flavor_text_entries": [
            {
                "version": {"name": "emerald"},
                "language": {"name": "es"},
                "flavor_text": f"  Entrada\n {name}\f limpia. ",
            },
            {
                "version": {"name": "emerald"},
                "language": {"name": "en"},
                "flavor_text": f"English {name} text.",
            },
        ],
    }


def _pokemon_data(pokemon_id, name, is_default=True):
    data = {
        "id": pokemon_id,
        "name": name,
        "is_default": is_default,
        "height": 4,
        "weight": 60,
        "stats": [
            {"stat": {"name": "hp"}, "base_stat": 35},
            {"stat": {"name": "attack"}, "base_stat": 55},
            {"stat": {"name": "special-attack"}, "base_stat": 50},
            {"stat": {"name": "defense"}, "base_stat": 40},
            {"stat": {"name": "special-defense"}, "base_stat": 50},
            {"stat": {"name": "speed"}, "base_stat": 90},
        ],
        "types": [
            {"slot": 1, "type": {"url": "https://pokeapi.co/api/v2/type/18/"}}
        ],
        "past_stats": [],
        "past_types": [],
        "sprites": {
            "front_default": f"{name}-front.png",
            "back_default": f"{name}-back.png",
            "front_shiny": f"{name}-front-shiny.png",
            "back_shiny": f"{name}-back-shiny.png",
            "generation-iii": {
                "emerald": {
                    "front_default": f"{name}-emerald-front.png",
                    "back_default": f"{name}-emerald-back.png",
                }
            },
        },
    }
    if pokemon_id == 25:
        data["past_stats"] = [
            {
                "generation": {"url": "https://pokeapi.co/api/v2/generation/3/"},
                "stats": [
                    {"stat": {"name": "special-defense"}, "base_stat": 40}
                ],
            }
        ]
    if pokemon_id == 35:
        data["past_types"] = [
            {
                "generation": {"url": "https://pokeapi.co/api/v2/generation/3/"},
                "types": [
                    {"slot": 1, "type": {"url": "https://pokeapi.co/api/v2/type/1/"}}
                ],
            }
        ]
    return data


def test_import_variety_historical_data_game_data_and_idempotency(db_session, monkeypatch):
    _seed_import_context(db_session)

    pikachu = _species_data(
        25,
        "pikachu",
        ["pikachu", "pikachu-mega", "pikachu-gmax", "pikachu-alola", "pikachu-galar", "pikachu-hisui", "pikachu-paldea"],
    )
    clefairy = _species_data(35, "clefairy", ["clefairy"])

    pokemon_responses = {
        "pikachu": _pokemon_data(25, "pikachu"),
        "clefairy": _pokemon_data(35, "clefairy"),
    }

    def fetch_json(url):
        if "/pokemon/" in url:
            name = url.rstrip("/").split("/")[-1]
            return pokemon_responses[name]
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr(import_pokemon, "fetch_json", fetch_json)

    import_pokemon.import_species(db_session, pikachu)
    import_pokemon.import_variety(db_session, pikachu)
    import_pokemon.import_species(db_session, clefairy)
    import_pokemon.import_variety(db_session, clefairy)
    db_session.commit()

    assert db_session.get(Pokemon, 25) is not None
    assert db_session.get(Pokemon, 35) is not None
    assert db_session.query(Pokemon).count() == 2

    pikachu_stats = db_session.scalar(select(PokemonStats).where(PokemonStats.pokemon_id == 25))
    assert pikachu_stats.special_defense == 40

    clefairy_type = db_session.scalar(select(PokemonType).where(PokemonType.pokemon_id == 35))
    assert clefairy_type.type_id == 1

    pikachu_game = db_session.scalar(select(PokemonGameData).where(PokemonGameData.pokemon_id == 25))
    assert pikachu_game.regional_dex_number == 25
    assert pikachu_game.flavor_text["es"] == "Entrada pikachu limpia."
    assert pikachu_game.game_id == 9
    assert pikachu_game.sprites["front_default"] == "pikachu-emerald-front.png"

    clefairy_game = db_session.scalar(select(PokemonGameData).where(PokemonGameData.pokemon_id == 35))
    assert clefairy_game.regional_dex_number is None

    import_pokemon.import_species(db_session, pikachu)
    import_pokemon.import_variety(db_session, pikachu)
    import_pokemon.import_species(db_session, clefairy)
    import_pokemon.import_variety(db_session, clefairy)
    db_session.commit()

    assert db_session.query(PokemonSpecies).count() == 2
    assert db_session.query(Pokemon).count() == 2
    assert db_session.query(PokemonStats).count() == 2
    assert db_session.query(PokemonType).count() == 2
    assert db_session.query(PokemonGameData).count() == 2


def test_import_evolutions_filters_species_after_gen_3(db_session, monkeypatch):
    _seed_import_context(db_session)

    for species_id, name, chain_id in [(133, "eevee", 67), (134, "vaporeon", 67), (470, "leafeon", 67), (112, "rhydon", 45), (464, "rhyperior", 45)]:
        db_session.add(PokemonSpecies(
            id=species_id,
            slug=name,
            names={"es": name, "en": name},
            introduced_generation_id=1,
            is_legendary=False,
            is_mythical=False,
            evolution_chain_id=chain_id,
        ))
    db_session.flush()

    eevee_chain = {
        "chain": {
            "species": {"url": "https://pokeapi.co/api/v2/pokemon-species/133/"},
            "evolution_details": [],
            "evolves_to": [
                {
                    "species": {"url": "https://pokeapi.co/api/v2/pokemon-species/134/"},
                    "evolution_details": [
                        {
                            "trigger": {"name": "use-item"},
                            "item": {"name": "water-stone"},
                        }
                    ],
                    "evolves_to": [],
                },
                {
                    "species": {"url": "https://pokeapi.co/api/v2/pokemon-species/470/"},
                    "evolution_details": [
                        {
                            "trigger": {"name": "use-item"},
                            "item": {"name": "leaf-stone"},
                        }
                    ],
                    "evolves_to": [],
                },
            ],
        }
    }

    monkeypatch.setattr(
        import_pokemon,
        "fetch_json",
        lambda url: eevee_chain if url.endswith("/evolution-chain/67/") else {},
    )

    import_pokemon.import_evolution_chain(db_session, 67)
    db_session.commit()

    evolution = db_session.scalar(
        select(Evolution).where(
            Evolution.from_species_id == 133,
            Evolution.to_species_id == 134,
        )
    )
    assert evolution is not None
    assert evolution.trigger == "use-item"
    assert evolution.conditions == {"item": "water-stone"}
    assert db_session.query(Evolution).count() == 1

    import_pokemon.import_evolution_chain(db_session, 67)
    db_session.commit()
    assert db_session.query(Evolution).count() == 1
