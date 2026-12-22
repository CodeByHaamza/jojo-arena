"""A tall prop that falls when it is beaten down: the clock tower of the Cairo rooftops
(Eyes of Heaven: it crumbles, then collapses on whoever is around it)."""

from helpers import NONE

from jojo_arena.characters import get_fighter
from jojo_arena.combat.match import Match
from jojo_arena.combat.rules import load_rules
from jojo_arena.engine.geometry import Vec2
from jojo_arena.stages import load_stage


def _rooftops() -> tuple[Match, object]:
    stage = load_stage("cairo_rooftops")
    kits = (get_fighter("jotaro_p3").kit, get_fighter("kakyoin").kit)
    match = Match(kits, load_rules(), stage.build_arena())
    tower = next(o for o in match.arena.obstacles if o.kind == "clock_tower")
    return match, tower


def test_beaten_down_it_crumbles_before_it_falls():
    match, tower = _rooftops()
    assert tower.collapse is not None
    assert tower.damage(tower.max_hp)  # the blow that undoes it
    assert tower.solid and tower.crumbling  # still up, shaking
    assert not tower.damage(50)  # nothing more to break while it comes down
    match.step((NONE, NONE))
    assert tower.fall_at is not None
    middle = match.arena.bounds.rect.center
    assert (tower.fall_at - middle).length() < (tower.rect.center - middle).length()


def test_it_crushes_whoever_is_under_it_either_side():
    match, tower = _rooftops()
    tower.damage(tower.max_hp)
    match.step((NONE, NONE))
    spot = tower.fall_at
    jotaro, kakyoin = match.fighters
    jotaro.pos = spot + Vec2(-6, 0)
    kakyoin.pos = spot + Vec2(8, 2)
    events = []
    for _ in range(tower.collapse.delay_f + 2):
        events += match.step((NONE, NONE))
    assert any(e.kind == "collapse" for e in events)
    assert tower.broken
    assert jotaro.hp < jotaro.max_hp and kakyoin.hp < kakyoin.max_hp


def test_far_from_it_nobody_is_hurt():
    match, tower = _rooftops()
    tower.damage(tower.max_hp)
    for fighter in match.fighters:
        fighter.pos = Vec2(400, 200)
    for _ in range(tower.collapse.delay_f + 2):
        match.step((NONE, NONE))
    assert tower.broken
    assert all(f.hp == f.max_hp for f in match.fighters)
