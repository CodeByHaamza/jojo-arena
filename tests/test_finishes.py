"""How a fight ends in style: All-Star Battle R's Situation Finish (an ultimate that wins
the fight, aimed at the arena's spot) and the GDD's dramatic finish ("To Be Continued"
after a Great Heat Attack or the arena itself)."""

import pygame
import pytest
from helpers import NONE

from jojo_arena.characters import get_fighter
from jojo_arena.combat.arena import FinishDef
from jojo_arena.combat.match import KoBlow, Strike
from jojo_arena.combat.rounds import Phase, RoundResult, Rounds
from jojo_arena.combat.rules import load_rules
from jojo_arena.engine.geometry import Vec2
from jojo_arena.stages import load_stage
from jojo_arena.ui.fight_view import FightView
from jojo_arena.ui.finishes import FINISHES, ToBeContinued, make_finish

SCREEN = (480, 270)


def _rounds(stage_id: str, rounds_to_win: int = 1, loser: str = "dio_p3") -> Rounds:
    stage = load_stage(stage_id)
    kits = (get_fighter("jotaro_p3").kit, get_fighter(loser).kit)
    return Rounds(kits, load_rules(), stage.build_arena, rounds_to_win)


def _knock_out(rounds: Rounds, by: str, push: Vec2) -> RoundResult:
    """Jotaro (0) wins the round: the KO blow is `by`, sending DIO along `push`."""
    loser = rounds.match.fighters[1]
    rounds.match.ko_blow = KoBlow(1, by, push)
    loser.hp = 0
    return RoundResult((0,), "ko")


def _toward(rounds: Rounds) -> Vec2:
    loser = rounds.match.fighters[1]
    return rounds.match.arena.finish.spot - loser.pos


def test_the_aim_must_point_at_the_spot():
    finish = FinishDef(Vec2(100, 0), 90, "wall_hole", 60)
    assert finish.aimed(Vec2(100, 100), Vec2(0, -1))
    assert finish.aimed(Vec2(100, 100), Vec2(0.6, -1))  # within 45 degrees
    assert not finish.aimed(Vec2(100, 100), Vec2(1, 0))
    assert not finish.aimed(Vec2(100, 100), Vec2(0, 1))


@pytest.mark.parametrize(
    ("stage_id", "look"),
    [
        ("dio_mansion", "wall_hole"),
        ("cairo_bridge", "road_roller"),
        ("cairo_rooftops", "water_tower"),
    ],
)
def test_an_ultimate_aimed_at_the_spot_plays_the_situation_finish(stage_id, look):
    rounds = _rounds(stage_id)
    result = _knock_out(rounds, "hha", _toward(rounds))
    finish = rounds._finish_for(result)
    assert finish is not None and finish.look == look
    assert finish.loser == 1 and finish.winner == 0
    assert finish.length_f > 0 and finish.hold_f > 0


def test_aimed_the_other_way_it_is_a_plain_knockout():
    rounds = _rounds("cairo_bridge")
    assert rounds._finish_for(_knock_out(rounds, "hha", -_toward(rounds))) is None


def test_a_great_heat_attack_aimed_elsewhere_still_ends_on_to_be_continued():
    rounds = _rounds("cairo_bridge")
    finish = rounds._finish_for(_knock_out(rounds, "gha", -_toward(rounds)))
    assert finish is not None and finish.look == "" and finish.length_f == 0


def test_the_arena_finishing_them_ends_on_to_be_continued():
    rounds = _rounds("cairo_night")
    finish = rounds._finish_for(_knock_out(rounds, "arena", Vec2(1, 0)))
    assert finish is not None and finish.look == ""


def test_an_ordinary_blow_ends_nothing_in_style():
    rounds = _rounds("cairo_bridge")
    assert rounds._finish_for(_knock_out(rounds, "", _toward(rounds))) is None


def test_only_the_round_that_wins_the_fight():
    rounds = _rounds("cairo_bridge", rounds_to_win=2)
    assert rounds._finish_for(_knock_out(rounds, "hha", _toward(rounds))) is None
    rounds.wins[0] = 1
    assert rounds._finish_for(_knock_out(rounds, "hha", _toward(rounds))) is not None


def test_the_end_of_the_round_waits_for_the_finish():
    rounds = _rounds("cairo_bridge")
    rules = rounds.rules
    assert rounds.outro_f == rules.round_outro_f
    rounds.finish = rounds._finish_for(_knock_out(rounds, "hha", _toward(rounds)))
    assert rounds.outro_f == rounds.finish.end_f > rules.round_outro_f


def test_the_match_remembers_what_knocked_them_out():
    rounds = _rounds("cairo_night")
    match = rounds.match
    jotaro, dio = match.fighters
    dio.hp = 1
    strike = Strike(
        damage=50,
        hitstun_f=30,
        blockstun_f=10,
        knockback=Vec2(3, 0),
        wall_bounce=False,
        hitstop_f=4,
        source=jotaro.pos,
        where=dio.pos,
        unblockable=True,
        ultimate="gha",
    )
    match._strike(jotaro, dio, strike)
    assert match.ko_blow is not None
    assert match.ko_blow.loser == 1 and match.ko_blow.by == "gha"
    assert match.ko_blow.push.x > 0


def test_the_arena_knocking_them_out_is_remembered_as_the_arena():
    rounds = _rounds("cairo_night")
    match = rounds.match
    dio = match.fighters[1]
    dio.hp = 1
    match._hazard_hit(dio, 50, 20, Vec2(1, 0))
    assert match.ko_blow is not None and match.ko_blow.by == "arena"


def test_a_whole_fight_ends_through_the_finish():
    """From the knockout to the end of the fight: the round waits for the finish."""
    rounds = _rounds("cairo_rooftops")
    while rounds.phase != Phase.FIGHT:
        rounds.step((NONE, NONE))
    result = _knock_out(rounds, "hha", _toward(rounds))
    rounds.match.slowmo = rounds.rules.ko_slowmo_f
    rounds.finish = rounds._finish_for(result)
    rounds._end_round(result)
    steps = 0
    while rounds.phase == Phase.ROUND_OVER:
        rounds.step((NONE, NONE))
        steps += 1
    assert rounds.phase == Phase.MATCH_OVER
    assert rounds.finish is not None and steps >= rounds.finish.end_f


@pytest.mark.parametrize("look", sorted(FINISHES))
@pytest.mark.parametrize("loser", ["dio_p3", "kakyoin", "polnareff"])
def test_a_situation_finish_plays_and_draws_from_end_to_end(look, loser, monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    try:
        stage_id = {"wall_hole": "dio_mansion", "road_roller": "cairo_bridge"}.get(
            look, "cairo_rooftops"
        )
        rounds = _rounds(stage_id, loser=loser)
        finish = rounds._finish_for(_knock_out(rounds, "hha", _toward(rounds)))
        defs = [get_fighter("jotaro_p3"), get_fighter(loser)]
        view = FightView(load_stage(stage_id), defs)
        scene = make_finish(view, rounds.match, finish, 1)
        surface = pygame.Surface(SCREEN)
        for frame in range(finish.length_f + 1):
            scene.update(frame)
            scene.draw(surface)
        tbc = ToBeContinued(surface)
        for _ in range(finish.hold_f):
            tbc.update()
            tbc.draw(surface)
    finally:
        pygame.display.quit()
