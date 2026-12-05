"""The frame budget: a step of simulation and a frame drawn stay far under 1/60 s.

Measured on 03/12/2026 in bot fights on the busiest arenas (Cairo rooftops with the clock
tower, the desert with its storm, the bridge, DIO's mansion): a step costs 0.1 ms on
average (0.4 ms at worst), a frame drawn 1 ms (3 ms at worst), and the x4 upscale to a
1080p window 0.8 ms - out of 16.7 ms. The limits here leave about ten times that, so a
busy shared runner does not fail them: they catch something that went quadratic, not a
millisecond.
"""

import random
import time

import pygame
import pytest

from jojo_arena.characters import get_fighter
from jojo_arena.combat.rounds import Rounds
from jojo_arena.combat.rules import load_rules
from jojo_arena.engine.actions import InputFrame
from jojo_arena.stages import load_stage
from jojo_arena.ui.fight_view import FightView

ACTIONS = ("light", "heavy", "special", "stand", "dash", "guard", "heart_heat")
DIRECTIONS = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (0.7071, 0.7071))
STEP_LIMIT_S = 2.0 / 1000  # per step, on average
FRAME_LIMIT_S = 10.0 / 1000  # per frame drawn, on average


def _frame(rng: random.Random) -> InputFrame:
    pressed = {a: 1 for a in ACTIONS if rng.random() < 0.07}
    held = {a for a in ACTIONS if rng.random() < 0.08} | set(pressed)
    return InputFrame(rng.choice(DIRECTIONS), frozenset(held), pressed)


def _rounds(p1: str, p2: str, stage_id: str):
    rules = load_rules()
    stage = load_stage(stage_id)
    defs = [get_fighter(p1), get_fighter(p2)]
    return Rounds((defs[0].kit, defs[1].kit), rules, stage.build_arena, 3), stage, defs, rules


def _step(rounds, rules, rng, step):
    if step % 120 == 0:  # full gauges: supers and time stops come out
        for fighter in rounds.match.fighters:
            fighter.hh = rules.hh_max
    return rounds.step((_frame(rng), _frame(rng)))


@pytest.mark.parametrize(
    "p1,p2,stage",
    [("dio_p3", "jotaro_p3", "cairo_rooftops"), ("ndoul", "avdol", "desert")],
)
def test_a_thousand_steps_fit_the_budget(p1, p2, stage):
    rounds, _, _, rules = _rounds(p1, p2, stage)
    rng = random.Random(stage)
    start = time.perf_counter()
    for step in range(1000):
        _step(rounds, rules, rng, step)
    per_step = (time.perf_counter() - start) / 1000
    assert per_step < STEP_LIMIT_S, f"{per_step * 1000:.2f} ms a step"


def test_drawing_fits_the_budget():
    import os

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    pygame.display.set_mode((480, 270))
    try:
        rounds, stage, defs, rules = _rounds("hol_horse", "kakyoin", "cairo_rooftops")
        view = FightView(stage, defs)
        screen = pygame.Surface((480, 270))
        rng = random.Random("draw")
        for step in range(200):  # past the round intro, into the fight
            view.on_events(_step(rounds, rules, rng, step), rounds.match)
        start = time.perf_counter()
        for step in range(300):
            view.on_events(_step(rounds, rules, rng, step), rounds.match)
            view.update(rounds.match)
            view.draw(screen, rounds.match)
        per_frame = (time.perf_counter() - start) / 300
    finally:
        pygame.display.quit()
    assert per_frame < FRAME_LIMIT_S, f"{per_frame * 1000:.2f} ms a frame"
