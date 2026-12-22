"""The arcade of a story's hero follows its journey: the Stardust Crusaders meet DIO's
men in the order of the manga, in the arenas that fit, and DIO last, on the bridge."""

from jojo_arena.characters import get_fighter, load_roster
from jojo_arena.stages import STAGE_IDS
from jojo_arena.ui.arcade_scene import BOSS, LADDER_LENGTH, arena_for, build_ladder, journey_of


def test_a_crusader_meets_the_enemies_in_the_order_of_the_journey():
    ladder = build_ladder("jotaro_p3", seed=1)
    assert ladder[0] == "kakyoin" and ladder[-1] == "dio_p3"
    assert ladder.index("hol_horse") < ladder.index("ndoul") < ladder.index("vanilla_ice")
    assert build_ladder("jotaro_p3", seed=2) == ladder  # the story, not a shuffle


def test_each_rung_in_the_arena_that_fits():
    def arena(opponent: str) -> str:
        return arena_for("jotaro_p3", get_fighter(opponent))

    assert arena("ndoul") == "desert"
    assert arena("vanilla_ice") == "dio_mansion"
    assert arena("dio_p3") == "cairo_bridge"


def test_a_crusader_does_not_meet_themselves():
    assert "kakyoin" not in build_ladder("kakyoin", seed=1)


def test_anyone_else_keeps_the_shuffled_ladder():
    assert journey_of("jonathan") is None
    ladder = build_ladder("jonathan", seed=3)
    assert len(ladder) == LADDER_LENGTH and ladder[-1] == BOSS


def test_the_journey_names_real_fighters_and_arenas():
    journey = journey_of("jotaro_p3")
    roster = {f.id for f in load_roster()}
    for stop in journey["stops"]:
        assert stop["fighter"] in roster
        assert stop.get("stage", "cairo_night") in STAGE_IDS
    assert journey["boss"] in roster and journey["boss_stage"] in STAGE_IDS
