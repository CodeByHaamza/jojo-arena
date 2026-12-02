"""The Egyptian desert where N'Doul waits: soft sand that slows the walk, the wrecks of
the fight (the Speedwagon Foundation's helicopter, the buggy Geb sank), and the sandstorm
the GDD gives it as an event."""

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


def test_walking_in_soft_sand_is_slower():
    stage = load_stage("desert")
    soft = next(s for s in stage.surfaces if s.pace < 1.0 and s.rect is not None)
    rules = load_rules()
    kits = (get_fighter("jotaro_p3").kit, get_fighter("ndoul").kit)

    def stride(start: Vec2) -> float:
        match = Match(kits, rules, stage.build_arena())
        jotaro = match.fighters[0]
        jotaro.pos = start.copy()
        match.fighters[1].pos = Vec2(start.x + 200, start.y)
        for _ in range(10):
            match.step((walk(1.0), NONE))
        return jotaro.pos.x - start.x

    inside = soft.rect.center
    outside = Vec2(stage.spawns[0].x, stage.spawns[0].y)
    assert not soft.rect.contains(outside)
    assert stride(inside) < stride(outside)


def test_the_storm_comes_and_goes():
    storm = load_stage("desert").weather[0]
    assert not storm.active(storm.first_f - 1)
    assert storm.active(storm.first_f + 1)
    assert not storm.active(storm.first_f + storm.last_f + 1)
    assert storm.active(storm.first_f + storm.every_f + 1)
