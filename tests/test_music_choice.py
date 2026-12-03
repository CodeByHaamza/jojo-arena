"""What music plays: the fighters' themes from the player's sound pack, round by round,
the arena's otherwise, and the music under "To Be Continued"."""

import pytest

from jojo_arena.engine import music
from jojo_arena.settings import parse_settings
from jojo_arena.ui.music import fight_track, fighter_theme, theme_names


@pytest.fixture
def pack(monkeypatch):
    """A pretend sound pack: the tracks named here exist, nothing else does."""
    tracks: set[str] = set()
    monkeypatch.setattr(music, "has", lambda name: name in tracks)
    return tracks


def test_a_fighter_has_a_game_theme_and_an_anime_theme():
    assert theme_names("jotaro_p3") == ("theme_jotaro_p3", "anime_jotaro_p3")


def test_the_preferred_kind_of_theme_first_then_the_other(pack):
    assert fighter_theme("dio_p3") is None
    pack.add("anime_dio_p3")
    assert fighter_theme("dio_p3", "asbr") == "anime_dio_p3"  # the only one there
    pack.add("theme_dio_p3")
    assert fighter_theme("dio_p3", "asbr") == "theme_dio_p3"
    assert fighter_theme("dio_p3", "anime") == "anime_dio_p3"


def test_the_fighters_take_turns_round_by_round(pack):
    pack.update({"theme_jotaro_p3", "theme_dio_p3"})
    ids = ("jotaro_p3", "dio_p3")
    assert fight_track(ids, 1, "cairo_bridge") == "theme_jotaro_p3"
    assert fight_track(ids, 2, "cairo_bridge") == "theme_dio_p3"
    assert fight_track(ids, 3, "cairo_bridge") == "theme_jotaro_p3"


def test_without_a_theme_the_other_fighter_s_then_the_arena_s(pack):
    ids = ("ndoul", "iggy")
    assert fight_track(ids, 1, "cairo_bridge") == "cairo_bridge"  # rendered by the game
    pack.add("theme_iggy")
    assert fight_track(ids, 1, "cairo_bridge") == "theme_iggy"


def test_a_player_can_prefer_the_arena_music(pack):
    pack.update({"theme_jotaro_p3", "theme_dio_p3"})
    assert fight_track(("jotaro_p3", "dio_p3"), 1, "cairo_bridge", "stage") == "cairo_bridge"


def test_the_preference_is_kept_in_the_settings():
    assert parse_settings({"fight_music": "anime"}).fight_music == "anime"
    assert parse_settings({"fight_music": "loud"}).fight_music == "asbr"
