import pytest

from db.models.core import Game, Generation, VersionGroup
from db.models.item import Item, ItemCategory
from db.models.location import Location, LocationItem, Region


@pytest.fixture
def seed_items_api_data(db_session):
    db_session.add(Generation(
        id=3,
        slug="generation-iii",
        names={"es": "Generación III", "en": "Generation III"},
    ))
    db_session.flush()

    db_session.add_all([
        VersionGroup(id=9, slug="emerald", generation_id=3),
        VersionGroup(id=10, slug="fire-red-leaf-green", generation_id=3),
    ])
    db_session.flush()

    db_session.add_all([
        Game(
            id=9,
            slug="emerald",
            pokeapi_slug="emerald",
            names={"es": "Esmeralda", "en": "Emerald"},
            cover_url=None,
            version_group_id=9,
        ),
        Game(
            id=10,
            slug="firered",
            pokeapi_slug="firered",
            names={"es": "Rojo Fuego", "en": "FireRed"},
            cover_url=None,
            version_group_id=10,
        ),
    ])
    db_session.add_all([
        ItemCategory(id=1, slug="medicine", names={"es": "Medicina", "en": "Medicine"}),
        ItemCategory(id=2, slug="evolution", names={"es": "Evolución", "en": "Evolution"}),
    ])
    db_session.flush()

    items = [
        Item(
            id=1,
            slug="potion",
            names={"es": "Poción", "en": "Potion"},
            category_id=1,
            cost=300,
            sprite_url="/items/potion.png",
            effect_entries={"es": "Restaura PS.", "en": "Restores HP."},
            introduced_generation_id=3,
        ),
        Item(
            id=2,
            slug="super-potion",
            names={"es": "Súper Poción", "en": "Super Potion"},
            category_id=1,
            cost=700,
            sprite_url="/items/super-potion.png",
            effect_entries={"es": "Restaura más PS.", "en": "Restores more HP."},
            introduced_generation_id=3,
        ),
        Item(
            id=3,
            slug="fire-stone",
            names={"es": "Piedra Fuego", "en": "Fire Stone"},
            category_id=2,
            cost=2100,
            sprite_url=None,
            effect_entries={"es": "Hace evolucionar.", "en": "Triggers evolution."},
            introduced_generation_id=3,
        ),
        Item(
            id=4,
            slug="revive",
            names={"es": "Revivir", "en": "Revive"},
            category_id=1,
            cost=1500,
            sprite_url="/items/revive.png",
            effect_entries={"es": "Revive a un Pokémon.", "en": "Revives a Pokémon."},
            introduced_generation_id=3,
        ),
        Item(
            id=5,
            slug="moon-stone",
            names={"es": "Piedra Lunar", "en": "Moon Stone"},
            category_id=2,
            cost=2100,
            sprite_url=None,
            effect_entries={"es": "Hace evolucionar.", "en": "Triggers evolution."},
            introduced_generation_id=3,
        ),
    ]
    db_session.add_all(items)

    db_session.add(Region(
        id=1,
        slug="hoenn",
        names={"es": "Hoenn", "en": "Hoenn"},
    ))
    db_session.flush()

    locations = [
        Location(
            id=1,
            slug="route-104",
            names={"es": "Ruta 104", "en": "Route 104"},
            region_id=1,
        ),
        Location(
            id=2,
            slug="petalburg-woods",
            names={"es": "Bosque Petalia", "en": "Petalburg Woods"},
            region_id=1,
        ),
        Location(
            id=3,
            slug="route-116",
            names={"es": "Ruta 116", "en": "Route 116"},
            region_id=1,
        ),
    ]
    db_session.add_all(locations)
    db_session.flush()

    db_session.add_all([
        LocationItem(
            id=1,
            game_id=9,
            location_id=2,
            item_id=1,
            how_to_get={"en": "Found on the ground."},
            is_hidden=False,
        ),
        LocationItem(
            id=2,
            game_id=9,
            location_id=1,
            item_id=1,
            how_to_get={"en": "Given by an NPC."},
            is_hidden=True,
        ),
        LocationItem(
            id=3,
            game_id=10,
            location_id=3,
            item_id=1,
            how_to_get={"en": "Found in a cave."},
            is_hidden=False,
        ),
        LocationItem(
            id=4,
            game_id=10,
            location_id=1,
            item_id=3,
            how_to_get={"en": "Found on the ground."},
            is_hidden=False,
        ),
    ])
    db_session.commit()


def test_list_items_includes_category_and_game_locations(client, seed_items_api_data):
    response = client.get("/api/v1/games/emerald/items")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 5
    assert body["limit"] == 25
    assert body["offset"] == 0
    assert [item["slug"] for item in body["items"]] == [
        "potion",
        "super-potion",
        "fire-stone",
        "revive",
        "moon-stone",
    ]

    potion = body["items"][0]
    assert set(potion) == {
        "id",
        "slug",
        "names",
        "cost",
        "sprite_url",
        "effect_entries",
        "introduced_generation_id",
        "category_slug",
        "category_names",
        "locations",
    }
    assert potion["category_slug"] == "medicine"
    assert potion["category_names"] == {"es": "Medicina", "en": "Medicine"}
    assert [location["location_slug"] for location in potion["locations"]] == [
        "petalburg-woods",
        "route-104",
    ]
    assert set(potion["locations"][0]) == {
        "location_id",
        "location_slug",
        "location_names",
        "how_to_get",
        "is_hidden",
    }


def test_item_pagination_returns_all_results_without_overlap(
    client,
    seed_items_api_data,
):
    first_page = client.get(
        "/api/v1/games/emerald/items",
        params={"limit": 2, "offset": 0},
    )
    second_page = client.get(
        "/api/v1/games/emerald/items",
        params={"limit": 2, "offset": 2},
    )
    last_page = client.get(
        "/api/v1/games/emerald/items",
        params={"limit": 2, "offset": 4},
    )

    assert first_page.status_code == second_page.status_code == last_page.status_code == 200
    assert [first_page.json()["total"], second_page.json()["total"], last_page.json()["total"]] == [5, 5, 5]
    assert [item["slug"] for item in first_page.json()["items"]] == ["potion", "super-potion"]
    assert [item["slug"] for item in second_page.json()["items"]] == ["fire-stone", "revive"]
    assert [item["slug"] for item in last_page.json()["items"]] == ["moon-stone"]

    paginated_slugs = [
        item["slug"]
        for response in (first_page, second_page, last_page)
        for item in response.json()["items"]
    ]
    assert paginated_slugs == ["potion", "super-potion", "fire-stone", "revive", "moon-stone"]


def test_item_category_filter_and_unknown_category(client, seed_items_api_data):
    response = client.get(
        "/api/v1/games/emerald/items",
        params={"category": "evolution"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert [item["slug"] for item in body["items"]] == ["fire-stone", "moon-stone"]
    assert all(item["category_slug"] == "evolution" for item in body["items"])

    missing_category = client.get(
        "/api/v1/games/emerald/items",
        params={"category": "not-a-category"},
    )
    assert missing_category.status_code == 200
    assert missing_category.json()["total"] == 0
    assert missing_category.json()["items"] == []


@pytest.mark.parametrize(
    ("search", "expected_slug"),
    [
        ("SUPER-POTION", "super-potion"),
        ("PIEDRA FUEGO", "fire-stone"),
        ("fIrE sToNe", "fire-stone"),
    ],
)
def test_item_search_by_slug_and_localized_names(
    client,
    seed_items_api_data,
    search,
    expected_slug,
):
    response = client.get(
        "/api/v1/games/emerald/items",
        params={"search": search},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert [item["slug"] for item in body["items"]] == [expected_slug]


def test_item_category_and_search_filters_are_combined(client, seed_items_api_data):
    matching = client.get(
        "/api/v1/games/emerald/items",
        params={"category": "medicine", "search": "POTION"},
    )
    no_match = client.get(
        "/api/v1/games/emerald/items",
        params={"category": "evolution", "search": "POTION"},
    )

    assert matching.status_code == no_match.status_code == 200
    assert matching.json()["total"] == 2
    assert [item["slug"] for item in matching.json()["items"]] == ["potion", "super-potion"]
    assert no_match.json()["total"] == 0
    assert no_match.json()["items"] == []


def test_item_locations_are_isolated_by_game_and_sorted(client, seed_items_api_data):
    emerald_response = client.get("/api/v1/games/emerald/items", params={"search": "potion"})
    firered_response = client.get("/api/v1/games/firered/items", params={"search": "potion"})

    assert emerald_response.status_code == firered_response.status_code == 200
    emerald_potion = emerald_response.json()["items"][0]
    firered_potion = firered_response.json()["items"][0]
    assert [location["location_slug"] for location in emerald_potion["locations"]] == [
        "petalburg-woods",
        "route-104",
    ]
    assert all(location["location_slug"] != "route-116" for location in emerald_potion["locations"])
    assert [location["location_slug"] for location in firered_potion["locations"]] == ["route-116"]


def test_item_without_location_returns_empty_locations(client, seed_items_api_data):
    response = client.get("/api/v1/games/emerald/items", params={"search": "revive"})

    assert response.status_code == 200
    assert response.json()["items"][0]["locations"] == []


def test_unknown_game_items_returns_404(client, seed_items_api_data):
    response = client.get("/api/v1/games/non-existent-game/items")

    assert response.status_code == 404
    assert response.json()["detail"] == "Game 'non-existent-game' not found"


@pytest.mark.parametrize(
    "params",
    [
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
        {"search": ""},
    ],
)
def test_invalid_item_query_params_return_422(
    client,
    seed_items_api_data,
    params,
):
    response = client.get("/api/v1/games/emerald/items", params=params)

    assert response.status_code == 422
