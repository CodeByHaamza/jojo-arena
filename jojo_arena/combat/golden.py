"""Reference fights: recorded inputs, and the state the fight must be in along the way.

The simulation has to give the same fight for the same inputs, always and everywhere:
replays depend on it, and an online mode would too. A reference fight is a replay with
checkpoints; playing it again and comparing says at which second a change turned it.
"""

from __future__ import annotations

from collections.abc import Callable

from jojo_arena.combat.replay import Replay
from jojo_arena.combat.rounds import Phase, Rounds

EVERY = 300  # steps between two checkpoints


def state_of(rounds: Rounds) -> list:
    """What both players would see: rounds, clock, then each fighter. Positions are
    rounded to a tenth of a pixel, so the last bits of a float do not count."""
    state: list = [rounds.round_number, list(rounds.wins), rounds.phase.name]
    for f in rounds.match.fighters:
        spot = [round(f.pos.x, 1), round(f.pos.y, 1)]
        state.append([f.hp, round(f.hh, 1), *spot, f.state.name, f.stance])
    return state


def play(replay: Replay, build: Callable[[dict], Rounds]) -> list[list]:
    """Play a replay to its end. Returns its checkpoints, the last one being the end."""
    rounds = build(replay.meta)
    checkpoints = []
    for step, frames in enumerate(replay.frames, start=1):
        rounds.step(frames)
        if step % EVERY == 0 or step == len(replay.frames):
            checkpoints.append(state_of(rounds))
    return checkpoints


def record(meta: dict, build: Callable[[dict], Rounds], players, most_steps: int) -> Replay:
    """Let `players` (two objects with `think`) fight once, and keep their inputs."""
    rounds, replay = build(meta), Replay(meta)
    while len(replay.frames) < most_steps and rounds.phase != Phase.MATCH_OVER:
        match = rounds.match
        first, second = (
            player.think(fighter, match.opponent(fighter), match.arena.obstacles)
            for player, fighter in zip(players, match.fighters, strict=True)
        )
        replay.record((first, second))
        rounds.step((first, second))
    return replay


def first_difference(expected: list[list], found: list[list]) -> int | None:
    """The step of the first checkpoint that is not the same (None: the same fight)."""
    for index, (a, b) in enumerate(zip(expected, found, strict=False)):
        if a != b:
            return (index + 1) * EVERY
    return None if len(expected) == len(found) else min(len(expected), len(found)) * EVERY
