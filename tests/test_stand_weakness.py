"""Geb is water, and fire reaches it: "Magician's Red's flames could partially evaporate it,
wounding N'Doul" (JoJo Wiki, "Geb"). Away under remote control, Geb is out of reach of
blows and shots - except the ones that burn, which wound N'Doul through it and send it
back."""

from helpers import NONE, kinds, make_duel, run_held

from jojo_arena.engine.geometry import Vec2

GEB = Vec2(200, 100)


def _geb_away(match):
    """N'Doul (player 2) has sent Geb out under remote control, to the middle."""
    avdol, ndoul = match.fighters
    ndoul.enter_remote("geb")
    ndoul.remote_pos = GEB.copy()
    return avdol, ndoul


def test_a_fire_shot_reaches_geb_and_wounds_ndoul():
    match = make_duel("avdol", "ndoul", p1=(60, 100), p2=(360, 100))
    avdol, ndoul = _geb_away(match)
    hp = ndoul.hp
    avdol.start_attack(avdol.kit.move("base", "special"), GEB)
    events = []
    for _ in range(120):
        events += match.step((NONE, NONE))
        if not ndoul.remote:
            break
    assert "stand_struck" in kinds(events)
    assert not ndoul.remote, "struck, Geb comes back"
    assert ndoul.hp < hp


def test_a_flaming_blow_on_geb_wounds_ndoul():
    match = make_duel("avdol", "ndoul", p1=(180, 100), p2=(360, 100))
    avdol, ndoul = _geb_away(match)
    hp = ndoul.hp
    avdol.facing = Vec2(1, 0)
    avdol.start_attack(avdol.kit.move("base", "heavy"), GEB)
    events = run_held(match, 40)
    assert "stand_struck" in kinds(events)
    assert ndoul.hp < hp and not ndoul.remote


def test_a_blow_without_fire_goes_through_geb():
    match = make_duel("avdol", "ndoul", p1=(180, 100), p2=(360, 100))
    avdol, ndoul = _geb_away(match)
    hp = ndoul.hp
    avdol.facing = Vec2(1, 0)
    avdol.start_attack(avdol.kit.move("base", "light"), GEB)
    events = run_held(match, 30)
    assert "stand_struck" not in kinds(events)
    assert ndoul.hp == hp and ndoul.remote


def test_a_stand_by_his_side_is_not_struck_through():
    """Only a Stand away is reached this way: at his side, a blow hits N'Doul himself."""
    match = make_duel("avdol", "ndoul", p1=(180, 100), p2=(360, 100))
    avdol, ndoul = match.fighters
    avdol.facing = Vec2(1, 0)
    avdol.start_attack(avdol.kit.move("base", "heavy"), GEB)
    events = run_held(match, 40)
    assert "stand_struck" not in kinds(events)
