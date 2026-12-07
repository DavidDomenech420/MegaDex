from etl.parsers import (
    clean_text,
    extract_bilingual,
    extract_game_flavor_text,
    extract_id_from_url,
)


def test_extract_bilingual_returns_spanish_and_english():
    entries = [
        {"language": {"name": "es"}, "name": "Lanzallamas"},
        {"language": {"name": "en"}, "name": "FlameThrower"},
        {"language": {"name": "it"}, "name": "Pikachu"},
        {"language": {"name": "ja"}, "name": "ピカチュウ"},
    ]

    assert extract_bilingual(entries) == {
        "es": "Lanzallamas",
        "en": "FlameThrower",
    }


def test_extract_bilingual_falls_back_to_english_when_spanish_is_missing():
    entries = [
        {"language": {"name": "en"}, "name": "FlameThrower"},
        {"language": {"name": "it"}, "name": "Pikachu"},
        {"language": {"name": "ja"}, "name": "ピカチュウ"},
    ]

    assert extract_bilingual(entries) == {
        "es": "FlameThrower",
        "en": "FlameThrower",
    }


def test_clean_text_normalizes_line_breaks_and_page_breaks():
    raw = "  Cuando  \n Pikachu \f ataca.  "

    assert clean_text(raw) == "Cuando Pikachu ataca."


def test_extract_id_from_url_with_trailing_slash():
    url = "https://pokeapi.co/api/v2/pokemon/25/"

    assert extract_id_from_url(url) == 25


def test_extract_id_from_url_without_trailing_slash():
    url = "https://pokeapi.co/api/v2/pokemon/25"

    assert extract_id_from_url(url) == 25


def test_extract_game_flavor_text_returns_clean_spanish_text():
    entries = [
        {
            "version": {"name": "emerald"},
            "language": {"name": "es"},
            "flavor_text": "  Texto\n español.\f",
        },
        {
            "version": {"name": "emerald"},
            "language": {"name": "en"},
            "flavor_text": "English text.",
        },
    ]

    assert extract_game_flavor_text(entries, "emerald") == {
        "es": "Texto español.",
        "en": "English text.",
    }


def test_extract_game_flavor_text_falls_back_to_clean_english_text():
    entries = [
        {
            "version": {"name": "emerald"},
            "language": {"name": "en"},
            "flavor_text": "  English\n flavor\f text. ",
        },
    ]

    assert extract_game_flavor_text(entries, "emerald") == {
        "es": "English flavor text.",
        "en": "English flavor text.",
    }


def test_extract_game_flavor_text_returns_none_for_unknown_game():
    entries = [
        {
            "version": {"name": "ruby"},
            "language": {"name": "en"},
            "flavor_text": "Ruby text.",
        },
    ]

    assert extract_game_flavor_text(entries, "emerald") is None
