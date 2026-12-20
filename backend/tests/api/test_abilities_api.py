import pytest

from db.models.core import Game, Generation, VersionGroup
from db.models.combat import Ability
from db.models.pokemon import (
    Pokemon,
    PokemonAbility,
    PokemonGameData,
    PokemonSpecies,
)


@pytest.fixture
def seed_abilities_api_data(db_session):
    db_session.add_all([
        Generation(
            id=3,
            slug="generation-iii",
            names={"es": "Generacion III", "en": "Generation III"},
        ),
        Generation(
            id=5,
            slug="generation-v",
            names={"es": "Generacion V", "en": "Generation V"},
        ),
    ])
    db_session.flush()

    db_session.add_all([
        VersionGroup(id=9, slug="emerald", generation_id=3),
        VersionGroup(id=11, slug="black-white", generation_id=5),
    ])
    db_session.add(Game(
        id=9,
        slug="esmeralda",
        pokeapi_slug="emerald",
        names={"es": "Esmeralda", "en": "Emerald"},
        cover_url=None,
        version_group_id=9,
    ))

    db_session.add_all([
        Ability(
            id=65,
            slug="overgrow",
            names={"es": "Espesura", "en": "Overgrow"},
            introduced_generation_id=3,
            effect_entries={"es": "Potencia los movimientos planta.", "en": "Boosts Grass moves."},
            flavor_text={"es": "Potencia los movimientos planta.", "en": "Boosts Grass moves."},
        ),
        Ability(
            id=26,
            slug="levitate",
            names={"es": "Levitación", "en": "Levitate"},
            introduced_generation_id=3,
            effect_entries={"es": "Inmunidad a movimientos tierra.", "en": "Evades Ground moves."},
            flavor_text={"es": "Evita movimientos tierra.", "en": "Avoids Ground moves."},
        ),
        Ability(
            id=34,
            slug="chlorophyll",
            names={"es": "Clorofila", "en": "Chlorophyll"},
            introduced_generation_id=3,
            effect_entries={"es": "Aumenta velocidad con sol.", "en": "Boosts speed in sun."},
            flavor_text={"es": "Aumenta velocidad con sol.", "en": "Boosts speed in sun."},
        ),
        Ability(
            id=158,
            slug="prankster",
            names={"es": "Bromista", "en": "Prankster"},
            introduced_generation_id=5,
            effect_entries={"es": "Da prioridad a movimientos estado.", "en": "Gives status moves priority."},
            flavor_text={"es": "Da prioridad a movimientos estado.", "en": "Gives status moves priority."},
        ),
    ])

    pokemon_specs = [
        (1, "bulbasaur"),
        (94, "gengar"),
        (92, "gastly"),
    ]
    for pokemon_id, slug in pokemon_specs:
        db_session.add(PokemonSpecies(
            id=pokemon_id,
            slug=slug,
            names={"es": slug, "en": slug},
            introduced_generation_id=1,
            is_legendary=False,
            is_mythical=False,
            evolution_chain_id=pokemon_id,
        ))
        db_session.flush()
        db_session.add(Pokemon(
            id=pokemon_id,
            species_id=pokemon_id,
            slug=slug,
            is_default=True,
            height=7,
            weight=69,
        ))
        db_session.flush()
        db_session.add(PokemonGameData(
            pokemon_id=pokemon_id,
            game_id=9,
            regional_dex_number=pokemon_id,
            flavor_text={"es": f"Entrada de {slug}", "en": f"{slug} entry"},
            sprites={"front_default": f"/sprites/{slug}.png"},
        ))

    db_session.add_all([
        PokemonAbility(
            pokemon_id=94,
            version_group_id=9,
            ability_id=26,
            slot=1,
            is_hidden=False,
        ),
        PokemonAbility(
            pokemon_id=92,
            version_group_id=9,
            ability_id=26,
            slot=1,
            is_hidden=False,
        ),
        PokemonAbility(
            pokemon_id=1,
            version_group_id=9,
            ability_id=65,
            slot=1,
            is_hidden=False,
        ),
        PokemonAbility(
            pokemon_id=1,
            version_group_id=9,
            ability_id=34,
            slot=3,
            is_hidden=True,
        ),
        PokemonAbility(
            pokemon_id=94,
            version_group_id=11,
            ability_id=34,
            slot=2,
            is_hidden=False,
        ),
    ])
    db_session.commit()


def test_list_abilities_game_aware(client, seed_abilities_api_data):
    response = client.get("/api/v1/games/esmeralda/abilities")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert [item["slug"] for item in body["items"]] == [
        "levitate",
        "chlorophyll",
        "overgrow",
    ]

    for item in body["items"]:
        assert set(item) == {
            "id",
            "slug",
            "names",
            "effect_entries",
            "flavor_text",
            "regular_pokemon",
            "hidden_pokemon",
        }
        for pokemon in item["regular_pokemon"] + item["hidden_pokemon"]:
            assert set(pokemon) == {
                "id",
                "slug",
                "names",
                "sprite_url",
                "slot",
            }


def test_levitate_regular_pokemon_sorted_by_id(client, seed_abilities_api_data):
    response = client.get(
        "/api/v1/games/esmeralda/abilities",
        params={"search": "levit"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    levitate = body["items"][0]
    assert [pokemon["id"] for pokemon in levitate["regular_pokemon"]] == [92, 94]
    assert [pokemon["slot"] for pokemon in levitate["regular_pokemon"]] == [1, 1]
    assert levitate["hidden_pokemon"] == []


def test_overgrow_regular_pokemon(client, seed_abilities_api_data):
    response = client.get(
        "/api/v1/games/esmeralda/abilities",
        params={"search": "over"},
    )

    assert response.status_code == 200
    overgrow = response.json()["items"][0]
    assert len(overgrow["regular_pokemon"]) == 1
    bulbasaur = overgrow["regular_pokemon"][0]
    assert bulbasaur["id"] == 1
    assert bulbasaur["slug"] == "bulbasaur"
    assert bulbasaur["slot"] == 1
    assert bulbasaur["sprite_url"] == "/sprites/bulbasaur.png"


def test_chlorophyll_hidden_pokemon_and_version_group_isolation(
    client,
    seed_abilities_api_data,
):
    response = client.get(
        "/api/v1/games/esmeralda/abilities",
        params={"search": "clor"},
    )

    assert response.status_code == 200
    chlorophyll = response.json()["items"][0]
    assert chlorophyll["regular_pokemon"] == []
    assert len(chlorophyll["hidden_pokemon"]) == 1
    bulbasaur = chlorophyll["hidden_pokemon"][0]
    assert bulbasaur["id"] == 1
    assert bulbasaur["slug"] == "bulbasaur"
    assert bulbasaur["slot"] == 3


@pytest.mark.parametrize(
    ("search", "expected_slug"),
    [
        ("levit", "levitate"),
        ("espes", "overgrow"),
        ("over", "overgrow"),
    ],
)
def test_ability_search(
    client,
    seed_abilities_api_data,
    search,
    expected_slug,
):
    response = client.get(
        "/api/v1/games/esmeralda/abilities",
        params={"search": search},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert [item["slug"] for item in body["items"]] == [expected_slug]


def test_ability_pagination(client, seed_abilities_api_data):
    response = client.get(
        "/api/v1/games/esmeralda/abilities",
        params={"limit": 1, "offset": 1},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert len(body["items"]) == 1
    assert body["items"][0]["slug"] == "chlorophyll"


def test_unknown_game_abilities_return_404(client, seed_abilities_api_data):
    response = client.get("/api/v1/games/juego-inexistente/abilities")

    assert response.status_code == 404
