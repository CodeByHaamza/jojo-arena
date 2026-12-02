"""The Egyptian desert where N'Doul waits: soft sand that slows the walk, the wrecks of
the fight (the Speedwagon Foundation's helicopter, the buggy Geb sank), and the sandstorm
the GDD gives it as an event."""

import pytest
from helpers import NONE, walk

from jojo_arena.characters import get_fighter
from jojo_arena.combat.hazards import SurfaceDef
from jojo_arena.combat.match import Match
from jojo_arena.combat.rules import load_rules
from jojo_arena.engine.geometry import Vec2
from jojo_arena.stages import STAGE_IDS, load_stage


def test_a_slow_floor_takes_some_of_the_walking_speed():
    surface = SurfaceDef.from_data({"grip": 1.0, "pace": 0.6})
    assert surface.pace == 0.6
    assert SurfaceDef.from_data({"grip": 0.5}).pace == 1.0  # oil and ice keep the pace


def test_the_desert_is_an_arena_of_part_three():
    assert "desert" in STAGE_IDS
    stage = load_stage("desert")
    assert stage.part == 3
    kinds = {p.kind for p in stage.props}
    assert {"helicopter", "buggy", "canteen"} <= kinds
    assert any(s.pace < 1.0 for s in stage.surfaces)
    assert stage.weather and stage.weather[0].look == "sandstorm"


def _stride(walker: str, start: Vec2) -> float:
    stage = load_stage("desert")
    kits = (get_fighter(walker).kit, get_fighter("ndoul").kit)
    match = Match(kits, load_rules(), stage.build_arena())
    body = match.fighters[0]
    body.pos = start.copy()
    match.fighters[1].pos = Vec2(start.x + 200, start.y)
    for _ in range(10):
        match.step((walk(1.0), NONE))
    return body.pos.x - start.x


def _soft_and_firm() -> tuple[Vec2, Vec2]:
    stage = load_stage("desert")
    soft = next(s for s in stage.surfaces if s.pace < 1.0 and s.rect is not None)
    outside = Vec2(stage.spawns[0].x, stage.spawns[0].y)
    assert not soft.rect.contains(outside)
    return soft.rect.center, outside


def test_walking_in_soft_sand_is_slower():
    inside, outside = _soft_and_firm()
    assert _stride("jotaro_p3", inside) < _stride("jotaro_p3", outside)


def test_a_flier_is_not_slowed_by_the_sand():
    inside, outside = _soft_and_firm()
    assert _stride("pet_shop", inside) == pytest.approx(_stride("pet_shop", outside))


def test_the_storm_is_an_event_of_the_arena():
    from jojo_arena.stages.base import StageOptions

    stage = load_stage("desert")
    assert stage.has_events
    assert stage.build_arena().weather == stage.weather
    assert stage.build_arena(StageOptions(events=False)).weather == ()


def _by_the_water(ally: str, walker: str, steps: int):
    """`walker` walks past the water hole while `ally` stands far away; the events."""
    stage = load_stage("desert")
    lurker = stage.lurkers[0]
    kits = (get_fighter(walker).kit, get_fighter(ally).kit)
    match = Match(kits, load_rules(), stage.build_arena())
    match.tick = lurker.first_f  # the round is far enough in
    match.arena.hazards.lurkers[0].rest = 0
    match.fighters[0].pos = lurker.spot + Vec2(-30, 0)
    match.fighters[1].pos = Vec2(420, 80)
    events = []
    for _ in range(steps):
        events += match.step((walk(0.3), NONE))
    return match, events


def test_geb_hears_a_step_by_the_water_and_strikes_there():
    lurker = load_stage("desert").lurkers[0]
    assert lurker.allies == ("ndoul",)
    match, events = _by_the_water("ndoul", "jotaro_p3", lurker.warning_f + 8)
    kinds = [e.kind for e in events]
    assert "lurker_warn" in kinds and "lurker_strike" in kinds
    jotaro = match.fighters[0]
    assert jotaro.hp < jotaro.max_hp


def test_without_ndoul_the_water_is_only_water():
    lurker = load_stage("desert").lurkers[0]
    _, events = _by_the_water("polnareff", "jotaro_p3", lurker.warning_f + 8)
    assert not any(e.kind.startswith("lurker") for e in events)


def test_standing_still_by_the_water_is_silent():
    stage = load_stage("desert")
    lurker = stage.lurkers[0]
    kits = (get_fighter("jotaro_p3").kit, get_fighter("ndoul").kit)
    match = Match(kits, load_rules(), stage.build_arena())
    match.arena.hazards.lurkers[0].rest = 0
    match.fighters[0].pos = lurker.spot + Vec2(-20, 0)
    match.fighters[1].pos = Vec2(420, 80)
    events = []
    for _ in range(60):
        events += match.step((NONE, NONE))
    assert not any(e.kind.startswith("lurker") for e in events)


def test_the_storm_comes_and_goes():
    storm = load_stage("desert").weather[0]
    assert not storm.active(storm.first_f - 1)
    assert storm.active(storm.first_f + 1)
    assert not storm.active(storm.first_f + storm.last_f + 1)
    assert storm.active(storm.first_f + storm.every_f + 1)
