"""Polnareff's Sand Kick: the sand stays on the floor, and Vanilla Ice, in Cream's void,
leaves a trail in it that shows him (JoJo Wiki: Polnareff "used the sand in the room to
track Cream's movements")."""

from helpers import NONE, make_duel, press, run_held, run_until


def _kick(match) -> None:
    """Polnareff (player 2) throws his sand kick, facing Vanilla Ice."""
    pol, ice = match.fighters[1], match.fighters[0]
    pol.start_attack(pol.kit.move("base", "light2"), ice.pos)
    run_until(match, lambda m: m.dusts, 40)


def _into_the_void(match) -> None:
    ice = match.fighters[0]
    match.step((press("stand"), NONE))
    run_until(match, lambda m: ice.stance == "stand" and ice.can_act(), 60)
    match.step((press("special", move=(1.0, 0.0)), NONE))
    run_held(match, 3)


def test_the_sand_kick_leaves_sand_on_the_floor():
    match = make_duel("vanilla_ice", "polnareff", p1=(100, 100), p2=(300, 100))
    _kick(match)
    assert len(match.dusts) == 1
    dust = match.dusts[0]
    assert dust.owner == 1 and dust.pos.x < match.fighters[1].pos.x  # in front of him


def test_in_the_sand_the_void_leaves_a_trail():
    match = make_duel("vanilla_ice", "polnareff", p1=(100, 100), p2=(300, 100))
    _kick(match)
    ice = match.fighters[0]
    _into_the_void(match)
    assert ice.vanished
    ice.pos = match.dusts[0].pos.copy()  # Cream passes over the sand
    events = match.step((NONE, NONE))
    assert not ice.vanished and ice.revealed_f > 0
    assert any(e.kind == "revealed" for e in events)


def test_outside_the_sand_he_stays_hidden():
    match = make_duel("vanilla_ice", "polnareff", p1=(100, 100), p2=(300, 100))
    _kick(match)
    ice = match.fighters[0]
    _into_the_void(match)
    match.step((NONE, NONE))
    assert ice.vanished
