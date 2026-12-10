import pytest

from db.models.core import (
    Game,
    Generation,
    Type,
    TypeEfficacy,
    VersionGroup,
)
from db.models.pokemon import (
    Evolution,
    Pokemon,
    PokemonGameData,
    PokemonSpecies,
    PokemonStats,
    PokemonType,
)


@pytest.fixture
def seed_api_data(db_session):
    db_session.add_all([
        Generation(
            id=1,
            slug="generation-i",
            names={"es": "Generacion I", "en": "Generation I"},
        ),
        Generation(
            id=3,
            slug="generation-iii",
            names={"es": "Generacion III", "en": "Generation III"},
        ),
    ])
    db_session.flush()

    db_session.add_all([
        VersionGroup(id=1, slug="red-blue", generation_id=1),
        VersionGroup(id=9, slug="emerald", generation_id=3),
    ])
    db_session.add_all([
        Game(
            id=1,
            slug="rojo",
            pokeapi_slug="red",
            names={"es": "Rojo", "en": "Red"},
            cover_url=None,
            version_group_id=1,
        ),
        Game(
            id=9,
            slug="esmeralda",
            pokeapi_slug="emerald",
            names={"es": "Esmeralda", "en": "Emerald"},
            cover_url=None,
            version_group_id=9,
        ),
    ])

    type_names = {
        1: "normal",
        5: "ground",
        8: "ghost",
        9: "steel",
        13: "electric",
        14: "psychic",
    }
    for type_id, slug in type_names.items():
        db_session.add(Type(
            id=type_id,
            slug=slug,
            names={"es": slug, "en": slug},
            introduced_generation_id=3,
        ))

    db_session.add_all([
        TypeEfficacy(
            generation_id=3,
            attacking_type_id=8,
            defending_type_id=9,
            damage_factor=50,
        ),
        TypeEfficacy(
            generation_id=3,
            attacking_type_id=8,
            defending_type_id=14,
            damage_factor=200,
        ),
        TypeEfficacy(
            generation_id=3,
            attacking_type_id=5,
            defending_type_id=9,
            damage_factor=200,
        ),
    ])

    species_specs = [
        (25, "pikachu", 156, 67, [(1, 13)], 35, 55, 40, 50, 40, 90),
        (376, "metagross", 192, 67, [(1, 9), (2, 14)], 80, 135, 130, 110, 60, 70),
        (35, "clefairy", None, 67, [(1, 1)], 95, 45, 48, 60, 65, 35),
        (133, "eevee", None, 67, [(1, 1)], 55, 55, 50, 45, 65, 55),
        (134, "vaporeon", None, 67, [(1, 13)], 130, 65, 60, 110, 95, 65),
    ]

    for (
        species_id,
        slug,
        regional_dex,
        chain_id,
        type_slots,
        hp,
        attack,
        defense,
        special_attack,
        special_defense,
        speed,
    ) in species_specs:
        db_session.add(PokemonSpecies(
            id=species_id,
            slug=slug,
            names={"es": slug, "en": slug},
            introduced_generation_id=1 if species_id < 151 else 3,
            is_legendary=False,
            is_mythical=False,
            evolution_chain_id=chain_id,
        ))
        db_session.flush()

        db_session.add(Pokemon(
            id=species_id,
            species_id=species_id,
            slug=slug,
            is_default=True,
            height=4,
            weight=60,
        ))
        db_session.flush()

        db_session.add(PokemonStats(
            pokemon_id=species_id,
            generation_id=3,
            hp=hp,
            attack=attack,
            defense=defense,
            special_attack=special_attack,
            special_defense=special_defense,
            speed=speed,
        ))
        for slot, type_id in type_slots:
            db_session.add(PokemonType(
                pokemon_id=species_id,
                generation_id=3,
                slot=slot,
                type_id=type_id,
            ))
        db_session.add(PokemonGameData(
            pokemon_id=species_id,
            game_id=9,
            regional_dex_number=regional_dex,
            flavor_text={"es": f"Entrada de {slug}", "en": f"{slug} entry"},
            sprites={"front_default": f"/sprites/{slug}.png"},
        ))

    db_session.add(Evolution(
        from_species_id=133,
        to_species_id=134,
        min_generation_id=1,
        trigger="use-item",
        conditions={"item": "water-stone"},
    ))
    db_session.commit()


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_list_games_grouped_by_generation(client, seed_api_data):
    response = client.get("/api/v1/games")

    assert response.status_code == 200
    body = response.json()
    assert [game["slug"] for game in body] == ["rojo", "esmeralda"]
    assert [game["generation_id"] for game in body] == [1, 3]
    assert all(
        set(game) == {
            "id",
            "slug",
            "names",
            "cover_url",
            "generation_id",
            "generation_names",
        }
        for game in body
    )


def test_list_pokemon_without_filters(client, seed_api_data):
    response = client.get("/api/v1/games/esmeralda/pokemon")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 5
    assert [item["species_id"] for item in body["items"]] == [25, 35, 133, 134, 376]


def test_list_pokemon_only_regional_dex(client, seed_api_data):
    response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params={"only_reg_dex": "true"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert [item["slug"] for item in body["items"]] == ["pikachu", "metagross"]


@pytest.mark.parametrize(
    ("types", "expected_slugs"),
    [
        (["steel"], ["metagross"]),
        (["normal"], ["clefairy", "eevee"]),
        (["steel", "psychic"], ["metagross"]),
        (["steel", "electric"], []),
    ],
)
def test_list_pokemon_filter_by_multiple_types(
    client,
    seed_api_data,
    types,
    expected_slugs,
):
    response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params=[("types", type_slug) for type_slug in types],
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == len(expected_slugs)
    assert [item["slug"] for item in body["items"]] == expected_slugs


def test_list_pokemon_search(client, seed_api_data):
    response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params={"search": "pika"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert [item["slug"] for item in body["items"]] == ["pikachu"]


def test_list_pokemon_pagination(client, seed_api_data):
    response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params={"limit": 2, "offset": 1},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 5
    assert len(body["items"]) == 2
    assert [item["species_id"] for item in body["items"]] == [35, 133]


def test_sort_dex_number_desc_regional(client, seed_api_data):
    response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params={
            "sort_by": "dex_number",
            "order": "desc",
            "only_reg_dex": "true",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert [item["slug"] for item in body["items"]] == ["metagross", "pikachu"]


def test_sort_dex_number_desc_national(client, seed_api_data):
    response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params={"sort_by": "dex_number", "order": "desc"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["items"][0]["slug"] == "metagross"
    assert body["items"][-1]["slug"] == "pikachu"


def test_sort_speed_desc_and_asc(client, seed_api_data):
    desc_response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params={"sort_by": "speed", "order": "desc"},
    )
    asc_response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params={"sort_by": "speed", "order": "asc"},
    )

    assert desc_response.status_code == 200
    assert asc_response.status_code == 200
    assert desc_response.json()["items"][0]["species_id"] == 25
    assert desc_response.json()["items"][-1]["species_id"] == 35
    assert [
        item["species_id"] for item in asc_response.json()["items"]
    ] == [35, 133, 134, 376, 25]


@pytest.mark.parametrize(
    ("sort_by", "expected_desc"),
    [
        ("hp", [134, 35, 376, 133, 25]),
        ("attack", [376, 134, 25, 133, 35]),
        ("defense", [376, 134, 133, 35, 25]),
        ("special_attack", [134, 376, 35, 25, 133]),
        ("special_defense", [134, 35, 133, 376, 25]),
    ],
)
def test_sort_rest_stats_desc(client, seed_api_data, sort_by, expected_desc):
    response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params={"sort_by": sort_by, "order": "desc"},
    )

    assert response.status_code == 200
    assert [item["species_id"] for item in response.json()["items"]] == expected_desc


def test_sort_tie_uses_stable_pokedex_id_desc_and_asc(client, seed_api_data):
    desc_response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params={"sort_by": "attack", "order": "desc"},
    )
    asc_response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params={"sort_by": "attack", "order": "asc"},
    )

    desc_attack_tie = [
        item["species_id"]
        for item in desc_response.json()["items"]
        if item["stats"]["attack"] == 55
    ]
    asc_attack_tie = [
        item["species_id"]
        for item in asc_response.json()["items"]
        if item["stats"]["attack"] == 55
    ]
    assert desc_attack_tie == [25, 133]
    assert asc_attack_tie == [25, 133]


@pytest.mark.parametrize(
    "params",
    [
        {"sort_by": "invalid"},
        {"order": "random"},
    ],
)
def test_invalid_sort_parameters_return_422(client, seed_api_data, params):
    response = client.get(
        "/api/v1/games/esmeralda/pokemon",
        params=params,
    )

    assert response.status_code == 422


def test_pikachu_detail_has_generation_3_special_defense(client, seed_api_data):
    response = client.get("/api/v1/games/esmeralda/pokemon/pikachu")

    assert response.status_code == 200
    assert response.json()["stats"]["special_defense"] == 40


def test_metagross_detail_defensive_matchups(client, seed_api_data):
    response = client.get("/api/v1/games/esmeralda/pokemon/metagross")

    assert response.status_code == 200
    matchups = {
        item["type"]["slug"]: item["multiplier"]
        for item in response.json()["defensive_matchups"]
    }
    assert matchups["ghost"] == 1.0
    assert matchups["ground"] == 2.0


def test_eevee_detail_evolution(client, seed_api_data):
    response = client.get("/api/v1/games/esmeralda/pokemon/eevee")

    assert response.status_code == 200
    evolutions = response.json()["evolutions"]
    assert len(evolutions) == 1
    assert evolutions[0]["to_slug"] == "vaporeon"
    assert evolutions[0]["trigger"] == "use-item"
    assert evolutions[0]["conditions"] == {"item": "water-stone"}


def test_unknown_game_returns_404(client, seed_api_data):
    response = client.get("/api/v1/games/juego-inexistente/pokemon")

    assert response.status_code == 404


def test_unknown_game_types_returns_404(client, seed_api_data):
    response = client.get("/api/v1/games/juego-inexistente/types")

    assert response.status_code == 404


def test_unknown_pokemon_returns_404(client, seed_api_data):
    response = client.get("/api/v1/games/esmeralda/pokemon/missingno")

    assert response.status_code == 404
