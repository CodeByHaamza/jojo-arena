"""The reference fights of tests/replays/: play them again, or write what they give now.

    python tools/golden_fights.py            # which ones still end the same
    python tools/golden_fights.py --write    # a change was meant to turn them: accept it
    python tools/golden_fights.py --record   # new inputs too, played by the computer

`tests/test_golden.py` plays them on every pull request. When it turns red, either the
change was not supposed to touch a fight (then it is a bug, and the step it names says
where to look), or it was (a balance value, a rule): then --write, and say so in the pull
request.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from jojo_arena.characters import get_fighter  # noqa: E402
from jojo_arena.combat.ai import CpuPlayer  # noqa: E402
from jojo_arena.combat.golden import first_difference, play, record  # noqa: E402
from jojo_arena.combat.replay import Replay  # noqa: E402
from jojo_arena.combat.rounds import Rounds  # noqa: E402
from jojo_arena.combat.rules import load_rules  # noqa: E402
from jojo_arena.stages import load_stage  # noqa: E402
from jojo_arena.stages.base import StageOptions  # noqa: E402

FOLDER = ROOT / "tests" / "replays"
MOST_STEPS = 60 * 60
# Between them: time stops, remote Stands, traps, projectiles, possession, props, sun,
# Hamon, grabs, arena events.
FIGHTS = {
    "time_stops": ("jotaro_p3", "dio_p3", "cairo_night"),
    "stands_sent_away": ("ndoul", "kakyoin", "desert"),
    "pillar_men": ("kars", "lisa_lisa", "air_supplena"),
    "hidden_and_magnets": ("vanilla_ice", "mariah", "dio_mansion"),
}


def build(meta: dict) -> Rounds:
    kits = tuple(get_fighter(who).kit for who in meta["fighters"])
    stage = load_stage(meta["stage"])
    options = StageOptions.from_data(meta["stage_options"])
    return Rounds(kits, load_rules(), lambda: stage.build_arena(options), meta["rounds_to_win"])


def read(path: Path) -> tuple[Replay, list]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return Replay.from_data(data), data["checkpoints"]


def write(path: Path, replay: Replay, checkpoints: list) -> None:
    """Still a replay the game can open, with the checkpoints beside it."""
    data = {**replay.to_data(), "checkpoints": checkpoints}
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--write", action="store_true", help="accept how the fights end now")
    parser.add_argument("--record", action="store_true", help="new inputs, by the computer")
    args = parser.parse_args(argv)
    if args.record:
        FOLDER.mkdir(parents=True, exist_ok=True)
        for seed, (name, (first, second, stage)) in enumerate(FIGHTS.items(), start=1):
            meta = {"mode": "versus", "fighters": [first, second], "stage": stage}
            meta |= {"stage_options": StageOptions().to_data(), "rounds_to_win": 1}
            players = CpuPlayer(3, seed * 2), CpuPlayer(3, seed * 2 + 1)
            replay = record(meta, build, players, MOST_STEPS)
            write(FOLDER / f"{name}.json", replay, play(replay, build))
            print(f"{name}: {len(replay.frames)} steps recorded")
        return 0
    turned = 0
    for path in sorted(FOLDER.glob("*.json")):
        replay, expected = read(path)
        found = play(replay, build)
        step = first_difference(expected, found)
        turned += step is not None
        print(f"{path.stem}: {'the same' if step is None else f'turns before step {step}'}")
        if args.write and step is not None:
            write(path, replay, found)
    return 1 if turned and not args.write else 0


if __name__ == "__main__":
    raise SystemExit(main())
