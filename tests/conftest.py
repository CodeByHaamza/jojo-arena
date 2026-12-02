"""What every test starts from.

A few things in the game are global on purpose (the language, the sound and music
players). A test that starts the whole game sets them and leaves them behind, and the
tests run in a different order on every worker: each test starts from the same place.
"""

import gc

import pytest

from jojo_arena.engine import audio, effects, font, i18n, music, sprites
from jojo_arena.ui import icons, sfx, widgets


@pytest.fixture(autouse=True)
def clean_globals():
    """In French (the default one follows the machine: an English Windows runner says
    "CPU" where the game says "IA"), with no sound or music player left by a game that
    has already quit its mixer."""
    i18n.set_language("fr")
    audio.set_player(None)
    music.set_player(None)
    yield
    i18n.set_language("fr")
    audio.set_player(None)
    music.set_player(None)


@pytest.fixture(autouse=True, scope="module")
def drop_caches():
    """The game keeps what it has drawn once (sprite sheets in every palette and colour,
    glows, words): right for a session of play, but a test worker runs the whole suite
    and would end up holding every sheet of the roster at once (the CI runner has 3 GB
    for three workers: a worker was killed for it on 02/12/2026). Each test file starts
    with the caches empty."""
    yield
    sprites._LOADED.clear()
    sprites._REPAINTED.clear()
    icons._cache.clear()
    for cached in (
        effects.radial_glow,
        effects.ellipse_shadow,
        font.render,
        sfx.render_word,
        widgets.veil,
    ):
        cached.cache_clear()
    gc.collect()
