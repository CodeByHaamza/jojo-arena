"""The faces in the character grid and the arcade ladder: a human is cut on its face, seen
from the front; a beast (Iggy, Pet Shop) on its head in profile, ears or crest above and
muzzle or beak ahead, on a ground light enough to see a black dog on."""

import pygame
import pytest

from jojo_arena.characters import get_fighter, load_roster
from jojo_arena.ui.portraits import FighterLook, cell_ground

FACE = 15


@pytest.fixture(scope="module")
def roster():
    return load_roster()


def _painted(surface: pygame.Surface) -> float:
    width, height = surface.get_size()
    painted = sum(1 for x in range(width) for y in range(height) if surface.get_at((x, y)).a)
    return painted / (width * height)


@pytest.mark.parametrize("fighter_id", ["iggy", "pet_shop"])
def test_a_beast_is_framed_on_its_head_in_profile(fighter_id):
    look = FighterLook(get_fighter(fighter_id))
    assert look.sprites.face is not None, "its sheet says where its head is"
    view, x, y = look.sprites.face
    assert view == "right"
    profile = FighterLook._frame(look.sprites, 0, view, False)
    body = profile.get_bounding_rect()
    cut = pygame.Rect(x - FACE // 2, y - FACE // 2, FACE, FACE)
    # The tallest point is the ears' or the hood's feathers' tip; the one furthest ahead
    # the nose or the beak: both are in the portrait.
    assert cut.top <= body.top, "the tips of the ears or the feathers are cut off"
    assert cut.right >= body.right, "the nose or the beak is cut off"


def test_a_human_keeps_its_front_face():
    look = FighterLook(get_fighter("jotaro_p3"))
    assert look.sprites.face is None


def test_every_face_fills_its_cell(roster):
    for fighter in roster:
        face = FighterLook(fighter).face(FACE)
        assert face.get_size() == (FACE, FACE), fighter.id
        assert _painted(face) > 0.55, f"{fighter.id}: the face is lost in its cell"


def test_no_cell_is_black(roster):
    for fighter in roster:
        assert sum(cell_ground(fighter)) >= 40, f"{fighter.id}: a black outline would vanish"
    assert cell_ground(get_fighter("iggy")) != (0, 0, 0)
