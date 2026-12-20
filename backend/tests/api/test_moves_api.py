import pytest

from db.models.core import Game, Generation, Type, VersionGroup
from db.models.combat import Learnset, Machine, Move
from db.models.pokemon import Pokemon, PokemonGameData, PokemonSpecies


@pytest.fixture
def seed_moves_api_data(db_session):
    db_session.add_all([
        Generation(id=1, slug="generation-i", names={"es": "Generacion I", "en": "Generation I"}),
        Generation(id=3, slug="generation-iii", names={"es": "Generacion III", "en": "Generation III"}),
        Generation(id=4, slug="generation-iv", names={"es": "Generacion IV", "en": "Generation IV"}),
    ])
    db_session.flush()

    db_session.add_all([
        VersionGroup(id=9, slug="emerald", generation_id=3),
        VersionGroup(id=8, slug="diamond-pearl", generation_id=4),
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
        Type(id=1, slug="normal", names={"es": "Normal", "en": "Normal"}, introduced_generation_id=1),
        Type(id=5, slug="ground", names={"es": "Tierra", "en": "Ground"}, introduced_generation_id=1),
        Type(id=11, slug="water", names={"es": "Agua", "en": "Water"}, introduced_generation_id=1),
    ])

    db_session.add_all([
        Move(
            id=89,
            slug="earthquake",
            names={"es": "Terremoto", "en": "Earthquake"},
            effect_entries={"es": "Causa gran dano.", "en": "Deals great damage."},
            type_id=5,
            damage_class="physical",
            power=100,
            accuracy=100,
            pp=10,
            priority=0,
            introduced_generation_id=1,
        ),
        Move(
            id=71,
            slug="absorb",
            names={"es": "Absorber", "en": "Absorb"},
            effect_entries={"es": "Absorbe energia.", "en": "Absorbs energy."},
            type_id=11,
            damage_class="special",
            power=20,
            accuracy=100,
            pp=20,
            priority=0,
            introduced_generation_id=1,
        ),
        Move(
            id=150,
            slug="splash",
            names={"es": "Salpicadura", "en": "Splash"},
            effect_entries=None,
            type_id=1,
            damage_class="status",
            power=None,
            accuracy=None,
            pp=40,
            priority=0,
            introduced_generation_id=1,
        ),
        Move(
            id=355,
            slug="roost",
            names={"es": "Respiro", "en": "Roost"},
            effect_entries=None,
            type_id=1,
            damage_class="status",
            power=None,
            accuracy=None,
            pp=10,
            priority=0,
            introduced_generation_id=4,
        ),
    ])

    db_session.add_all([
        Machine(
            version_group_id=9,
            move_id=89,
            machine_number="TM26",
            is_hm=False,
        ),
        Machine(
            version_group_id=8,
            move_id=150,
            machine_number="TM99",
            is_hm=False,
        ),
    ])

    for species_id, slug in ((1, "bulbasaur"), (4, "charmander")):
        db_session.add(PokemonSpecies(
            id=species_id,
            slug=slug,
            names={"es": slug, "en": slug},
            introduced_generation_id=1,
            is_legendary=False,
            is_mythical=False,
            evolution_chain_id=species_id,
        ))
        db_session.flush()
        db_session.add(Pokemon(
            id=species_id,
            species_id=species_id,
            slug=slug,
            is_default=True,
            height=7,
            weight=69,
        ))
        db_session.flush()
        db_session.add(PokemonGameData(
            pokemon_id=species_id,
            game_id=9,
            regional_dex_number=species_id,
            flavor_text={"es": f"Entrada de {slug}", "en": f"{slug} entry"},
            sprites={"front_default": f"/sprites/{slug}.png"},
        ))

    db_session.add_all([
        Learnset(
            pokemon_id=4,
            move_id=89,
            version_group_id=9,
            learn_method="level-up",
            level_learned_at=5,
        ),
        Learnset(
            pokemon_id=1,
            move_id=89,
            version_group_id=9,
            learn_method="level-up",
            level_learned_at=20,
        ),
        Learnset(
            pokemon_id=1,
            move_id=89,
            version_group_id=9,
            learn_method="machine",
            level_learned_at=0,
        ),
        Learnset(
            pokemon_id=4,
            move_id=89,
            version_group_id=8,
            learn_method="egg",
            level_learned_at=0,
        ),
    ])
    db_session.commit()


def test_list_moves_game_aware(client, seed_moves_api_data):
    response = client.get("/api/v1/games/esmeralda/moves")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert [item["slug"] for item in body["items"]] == ["absorb", "earthquake", "splash"]
    for item in body["items"]:
        assert set(item) == {
            "id",
            "slug",
            "names",
            "type",
            "damage_class",
            "power",
            "accuracy",
            "pp",
            "priority",
        }
        assert set(item["type"]) == {"id", "slug", "names"}


@pytest.mark.parametrize(
    ("params", "expected_slugs"),
    [
        ({"type": "ground"}, ["earthquake"]),
        ({"damage_class": "physical"}, ["earthquake"]),
        ({"damage_class": "special"}, ["absorb"]),
        ({"damage_class": "status"}, ["splash"]),
        ({"search": "terrem"}, ["earthquake"]),
        ({"search": "abs"}, ["absorb"]),
        ({"search": "earthquake"}, ["earthquake"]),
        (
            {"type": "ground", "damage_class": "physical", "search": "terrem"},
            ["earthquake"],
        ),
    ],
)
def test_move_filters(client, seed_moves_api_data, params, expected_slugs):
    response = client.get("/api/v1/games/esmeralda/moves", params=params)

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == len(expected_slugs)
    assert [item["slug"] for item in body["items"]] == expected_slugs


def test_move_pagination_keeps_filtered_total(client, seed_moves_api_data):
    response = client.get(
        "/api/v1/games/esmeralda/moves",
        params={"limit": 1, "offset": 1},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert len(body["items"]) == 1


@pytest.mark.parametrize(
    ("move_slug", "machine"),
    [
        ("earthquake", {"machine_number": "TM26", "is_hm": False}),
        ("absorb", None),
        ("splash", None),
    ],
)
def test_move_detail_machine(client, seed_moves_api_data, move_slug, machine):
    response = client.get(f"/api/v1/games/esmeralda/moves/{move_slug}")

    assert response.status_code == 200
    body = response.json()
    assert body["machine"] == machine
    assert set(body) == {
        "id",
        "slug",
        "names",
        "type",
        "damage_class",
        "power",
        "accuracy",
        "pp",
        "priority",
        "effect_entries",
        "machine",
        "learners",
    }


def test_earthquake_learners_are_grouped_and_sorted_by_pokemon_id(
    client,
    seed_moves_api_data,
):
    response = client.get("/api/v1/games/esmeralda/moves/earthquake")

    assert response.status_code == 200
    learners = response.json()["learners"]
    assert set(learners) == {"level-up", "machine", "tutor", "egg"}
    assert [item["id"] for item in learners["level-up"]] == [1, 4]
    assert [item["slug"] for item in learners["level-up"]] == ["bulbasaur", "charmander"]
    assert [item["slug"] for item in learners["machine"]] == ["bulbasaur"]
    assert learners["egg"] == []

    for item in learners["level-up"] + learners["machine"]:
        assert set(item) == {
            "id",
            "slug",
            "names",
            "sprite_url",
            "level_learned_at",
        }


@pytest.mark.parametrize(
    "url",
    [
        "/api/v1/games/juego-inexistente/moves",
        "/api/v1/games/juego-inexistente/moves/earthquake",
    ],
)
def test_unknown_game_moves_return_404(client, seed_moves_api_data, url):
    response = client.get(url)

    assert response.status_code == 404


@pytest.mark.parametrize(
    "move_slug",
    ["movimiento-falso", "roost"],
)
def test_unknown_or_gen4_move_returns_404(client, seed_moves_api_data, move_slug):
    response = client.get(f"/api/v1/games/esmeralda/moves/{move_slug}")

    assert response.status_code == 404
