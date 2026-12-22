import pytest

from db.models.core import Game, Generation, Type, TypeEfficacy, VersionGroup


@pytest.fixture
def seed_typechart_api_data(db_session):
    db_session.add_all([
        Generation(id=1, slug="generation-i", names={"es": "Generación I", "en": "Generation I"}),
        Generation(id=2, slug="generation-ii", names={"es": "Generación II", "en": "Generation II"}),
        Generation(id=3, slug="generation-iii", names={"es": "Generación III", "en": "Generation III"}),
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

    db_session.add_all([
        Type(id=1, slug="normal", names={"es": "Normal", "en": "Normal"}, introduced_generation_id=1),
        Type(id=5, slug="ground", names={"es": "Tierra", "en": "Ground"}, introduced_generation_id=1),
        Type(id=8, slug="ghost", names={"es": "Fantasma", "en": "Ghost"}, introduced_generation_id=1),
        Type(id=9, slug="steel", names={"es": "Acero", "en": "Steel"}, introduced_generation_id=2),
        Type(id=17, slug="dark", names={"es": "Siniestro", "en": "Dark"}, introduced_generation_id=2),
        Type(id=10001, slug="unknown", names={"es": "Desconocido", "en": "Unknown"}, introduced_generation_id=1),
    ])
    db_session.add_all([
        TypeEfficacy(
            generation_id=1,
            attacking_type_id=1,
            defending_type_id=5,
            damage_factor=50,
        ),
        TypeEfficacy(
            generation_id=3,
            attacking_type_id=1,
            defending_type_id=5,
            damage_factor=200,
        ),
        TypeEfficacy(
            generation_id=3,
            attacking_type_id=5,
            defending_type_id=1,
            damage_factor=50,
        ),
        TypeEfficacy(
            generation_id=3,
            attacking_type_id=8,
            defending_type_id=1,
            damage_factor=0,
        ),
        TypeEfficacy(
            generation_id=3,
            attacking_type_id=1,
            defending_type_id=8,
            damage_factor=100,
        ),
    ])
    db_session.commit()


def test_typechart_returns_types_and_complete_matrix(client, seed_typechart_api_data):
    response = client.get("/api/v1/games/esmeralda/type-chart")

    assert response.status_code == 200
    body = response.json()
    expected_slugs = {"normal", "ground", "ghost", "steel", "dark"}
    assert {type_item["slug"] for type_item in body["types"]} == expected_slugs
    assert all(
        set(type_item) == {"id", "slug", "names"}
        and type_item["names"]["en"]
        for type_item in body["types"]
    )
    assert set(body["matrix"]) == expected_slugs
    assert all(set(row) == expected_slugs for row in body["matrix"].values())
    assert all(
        isinstance(multiplier, float)
        for row in body["matrix"].values()
        for multiplier in row.values()
    )


def test_typechart_converts_damage_factors_and_defaults_to_neutral(
    client,
    seed_typechart_api_data,
):
    response = client.get("/api/v1/games/esmeralda/type-chart")

    assert response.status_code == 200
    matrix = response.json()["matrix"]
    assert matrix["normal"]["ground"] == 2.0
    assert matrix["ground"]["normal"] == 0.5
    assert matrix["ghost"]["normal"] == 0.0
    assert matrix["normal"]["ghost"] == 1.0
    assert matrix["ground"]["ghost"] == 1.0


def test_typechart_isolates_types_and_efficacies_by_game_generation(
    client,
    seed_typechart_api_data,
):
    red_response = client.get("/api/v1/games/rojo/type-chart")
    emerald_response = client.get("/api/v1/games/esmeralda/type-chart")

    assert red_response.status_code == 200
    assert emerald_response.status_code == 200
    red_body = red_response.json()
    emerald_body = emerald_response.json()

    assert {type_item["slug"] for type_item in red_body["types"]} == {
        "normal",
        "ground",
        "ghost",
    }
    assert "steel" not in red_body["matrix"]
    assert "dark" not in red_body["matrix"]
    assert "unknown" not in emerald_body["matrix"]
    assert red_body["matrix"]["normal"]["ground"] == 0.5
    assert emerald_body["matrix"]["normal"]["ground"] == 2.0


def test_typechart_unknown_game_returns_404(client, seed_typechart_api_data):
    response = client.get("/api/v1/games/juego-inexistente/type-chart")

    assert response.status_code == 404
