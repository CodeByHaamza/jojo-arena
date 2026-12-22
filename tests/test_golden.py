"""Reference fights: the same inputs give the same fight, today and on every machine.

If a fight turned and the change was meant to (a balance value, a rule):
`python tools/golden_fights.py --write`. If it was not meant to, it is a bug.
"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from golden_fights import FIGHTS, FOLDER, build, read  # noqa: E402

from jojo_arena.combat.golden import EVERY, first_difference, play  # noqa: E402
from jojo_arena.engine.actions import NEUTRAL  # noqa: E402


def test_every_reference_fight_is_there():
    assert {path.stem for path in FOLDER.glob("*.json")} == set(FIGHTS)


@pytest.mark.parametrize("name", FIGHTS)
def test_a_reference_fight_ends_as_it_always_did(name):
    replay, expected = read(FOLDER / f"{name}.json")
    step = first_difference(expected, play(replay, build))
    assert step is None, (
        f"{name} turns before step {step} (second {step // 60}). Meant to? "
        "python tools/golden_fights.py --write. Not meant to? It is a bug."
    )


def test_a_change_is_seen_and_located():
    replay, expected = read(FOLDER / "time_stops.json")
    for step in range(EVERY, EVERY + 200):  # nobody touches anything for a while
        replay.frames[step] = (NEUTRAL, NEUTRAL)
    assert first_difference(expected, play(replay, build)) == 2 * EVERY
    assert first_difference(expected, expected) is None
    assert first_difference(expected, expected[:-1]) is not None
