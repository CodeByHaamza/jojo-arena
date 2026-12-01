"""Emperor's bullets: they weave as they fly, go round the props in their way, and a
volley comes in from every side (JoJo Wiki, "Emperor": round Silver Chariot's sword, a
U-turn, down a pipe he cannot see)."""

import math

from helpers import OPEN_BOUNDS

from jojo_arena.characters import get_fighter
from jojo_arena.combat.arena import Arena, Obstacle
from jojo_arena.combat.kit import ProjectileDef
from jojo_arena.combat.projectile import Projectile
from jojo_arena.engine.geometry import Rect, Vec2


def arena(*rects: Rect) -> Arena:
    return Arena(
        OPEN_BOUNDS, (Vec2(50, 100), Vec2(350, 100)), [Obstacle("crate", r, 999) for r in rects]
    )


def fly(shot: Projectile, where: Arena, steps: int, target: Vec2 | None = None) -> list[Vec2]:
    path = []
    for _ in range(steps):
        if target is not None and shot.defn.homing:
            shot.steer(target, shot.defn.homing)
        shot.acrobatics(where)
        shot.update(where)
        path.append(shot.pos.copy())
        if not shot.alive:
            break
    return path


def test_a_weaving_shot_swings_side_to_side_and_keeps_its_speed():
    defn = ProjectileDef(4, 2, 10, 120, 10, 1, 2, weave=math.radians(8))
    shot = Projectile(0, Vec2(40, 100), Vec2(4, 0), defn, 120)
    path = fly(shot, arena(), 60)
    ys = [p.y for p in path]
    assert max(ys) > 102 and min(ys) < 98  # it went both ways off the straight line
    assert abs(shot.velocity.length() - 4) < 1e-6


def test_a_plain_shot_flies_straight():
    defn = ProjectileDef(4, 2, 10, 120, 10, 1, 2)
    shot = Projectile(0, Vec2(40, 100), Vec2(4, 0), defn, 120)
    path = fly(shot, arena(), 40)
    assert all(abs(p.y - 100) < 1e-6 for p in path)


def test_a_dodging_shot_goes_round_a_crate_in_its_way():
    crate = Rect(120, 90, 20, 20)
    defn = ProjectileDef(4, 2, 10, 120, 10, 1, 2, dodge=True)
    shot = Projectile(0, Vec2(40, 100), Vec2(4, 0), defn, 120)
    path = fly(shot, arena(crate), 60)
    assert shot.alive
    assert any(p.x > 150 for p in path)  # it got past the crate


def test_a_plain_shot_stops_on_the_same_crate():
    crate = Rect(120, 90, 20, 20)
    defn = ProjectileDef(4, 2, 10, 120, 10, 1, 2)
    shot = Projectile(0, Vec2(40, 100), Vec2(4, 0), defn, 120)
    fly(shot, arena(crate), 60)
    assert not shot.alive


def test_shots_of_one_volley_swing_differently():
    defn = ProjectileDef(4, 2, 10, 120, 10, 1, 2, weave=math.radians(8))
    a = Projectile(0, Vec2(40, 100), Vec2(4, 0), defn, 120, phase=0.0)
    b = Projectile(0, Vec2(40, 100), Vec2(4, 0), defn, 120, phase=2.4)
    pa, pb = fly(a, arena(), 30), fly(b, arena(), 30)
    assert any(abs(x.y - y.y) > 2 for x, y in zip(pa, pb, strict=True))


def test_eat_this_is_ridden_by_the_camera_and_flies_acrobatically():
    kit = get_fighter("hol_horse").kit
    for name in ("hha", "hha_boosted"):
        shot = kit.shared_moves[name].projectile
        assert shot.camera == "follow"
        assert shot.weave > 0 and shot.dodge
    steered = kit.stances["base"].moves["special_alt"].projectile
    assert steered.camera == "frame" and steered.dodge


def test_a_late_homing_shot_flies_its_own_way_first():
    defn = ProjectileDef(4, 2, 10, 120, 10, 1, 2, homing=math.radians(10), homing_delay_f=10)
    shot = Projectile(0, Vec2(40, 100), Vec2(0, -4), defn, 120)
    from helpers import make_match

    match = make_match()
    match.projectiles.append(shot)
    for _ in range(9):
        match._update_projectiles()
    assert abs(shot.velocity.x) < 1e-6  # still straight up
    for _ in range(10):
        match._update_projectiles()
    assert abs(shot.velocity.x) > 0.5  # now turning toward the opponent
