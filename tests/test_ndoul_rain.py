"""N'Doul's rain: after "Not another step closer...", the water Geb threw up rains down
around the spot a while, and whoever stands in it is heard, even standing still (Eyes of
Heaven: "Water will temporarily rain down in a radius around the area the skill was
performed", "automatically highlighting any opponents even if they are airborne or
standing still")."""

from helpers import NONE, make_duel, run_until

from jojo_arena.engine.geometry import Vec2


def _spout(match):
    """N'Doul (player 1) brings Geb up out of the floor under Jotaro."""
    ndoul, jotaro = match.fighters
    ndoul.start_attack(ndoul.kit.move("base", "special"), match.target_for(ndoul))
    run_until(match, lambda m: m.dusts, 60)
    return ndoul, jotaro


def _settle(match) -> None:
    """Until the spout's blow is over: the impact freeze, Jotaro thrown up and landing."""
    ndoul, jotaro = match.fighters
    run_until(match, lambda m: m.hitstop == 0 and jotaro.can_act() and ndoul.can_act(), 120)


def test_the_spout_leaves_rain_where_geb_came_up():
    match = make_duel("ndoul", "jotaro_p3", p1=(100, 130), p2=(300, 130))
    _spout(match)
    rain = match.dusts[0]
    assert rain.defn.look == "rain" and rain.defn.heard
    assert (rain.pos - Vec2(300, 130)).length() < 2  # under him, not in front of N'Doul


def test_in_the_rain_standing_still_does_not_hide_you():
    match = make_duel("ndoul", "jotaro_p3", p1=(100, 130), p2=(300, 130))
    ndoul, jotaro = _spout(match)
    _settle(match)
    rain = match.dusts[0]
    jotaro.pos = rain.pos + Vec2(10, 4)  # still, silent, but in the rain
    match.heard[jotaro.index] = Vec2(200, 200)
    match.step((NONE, NONE))
    assert match.target_for(ndoul) == jotaro.pos


def test_out_of_the_rain_silence_still_works():
    match = make_duel("ndoul", "jotaro_p3", p1=(100, 130), p2=(300, 130))
    ndoul, jotaro = _spout(match)
    _settle(match)
    jotaro.pos = Vec2(420, 60)
    match.heard[jotaro.index] = Vec2(200, 200)
    match.step((NONE, NONE))
    assert match.target_for(ndoul) == Vec2(200, 200)


def test_the_rain_stops():
    match = make_duel("ndoul", "jotaro_p3", p1=(100, 130), p2=(300, 130))
    _spout(match)
    life = match.dusts[0].life
    run_until(match, lambda m: not m.dusts, life + 60)  # + the impact freeze
    assert not match.dusts
