"""Trials: the combos of a kit to land one after the other, in training.

Nothing to write for a new fighter: the trials come from its kit. Its strings, then what
each one opens onto (a special, a super), from the shortest to the longest. A trial is
done when its blows land in order, without the opponent getting out.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field

from jojo_arena.combat.arena import Arena
from jojo_arena.combat.events import Event
from jojo_arena.combat.fighter import Attack, Fighter
from jojo_arena.combat.kit import Kit, MoveDef
from jojo_arena.combat.match import Match
from jojo_arena.combat.rules import Rules
from jojo_arena.combat.training import Training
from jojo_arena.engine.actions import NEUTRAL, InputFrame, quantize_8
from jojo_arena.engine.geometry import Rect, RoundedRect, Vec2

SUPERS = ("hha", "gha")
GAPS = (20, 28, 40)  # px between them when a trial is tried out
TRY_F = 240


@dataclass(frozen=True)
class Step:
    """One blow of a trial, and the button that brings it out."""

    move: MoveDef
    button: str  # light, heavy, special, heart_heat
    direction: bool = False  # with a direction held


@dataclass(frozen=True)
class Trial:
    stance: str
    steps: tuple[Step, ...]

    @property
    def key(self) -> str:
        """Names the trial in the settings: the same as long as its moves are."""
        return ":".join((self.stance, *(step.move.name for step in self.steps)))


def _strikes(move: MoveDef | None) -> bool:
    """A blow meant to land, thrown or struck (not a stance, a counter, a time stop...)."""
    if move is None or move.counter or move.vanish or move.unblockable and move.startup_f > 30:
        return False
    return move.damage > 0 or move.projectile is not None


def _strings(kit: Kit, stance: str) -> Iterator[tuple[Step, ...]]:
    """Every way a string goes: the same button again, or each button of a branching
    chain. Each one is given whole, up to its last blow."""

    def follow(steps: tuple[Step, ...]) -> Iterator[tuple[Step, ...]]:
        last = steps[-1]
        ways = list(last.move.chains)
        if last.move.chain:
            ways.append((last.button, last.move.chain))
        used = {step.move.name for step in steps}
        moves = [(button, kit.move(stance, name)) for button, name in ways if name not in used]
        nexts = [Step(move, button) for button, move in moves if _strikes(move)]
        if not nexts:
            yield steps
        for step in nexts:
            yield from follow((*steps, step))

    for button in ("light", "heavy"):
        move = kit.move(stance, button)
        if _strikes(move):
            yield from follow((Step(move, button),))


def _enders(kit: Kit, stance: str, last: Step) -> Iterator[Step]:
    """What a blow that lands opens onto: the moves it cancels into, then the supers."""
    for button in last.move.cancel_on_hit:
        if button == last.button or last.move.chain_for(button):
            continue  # the same button goes on with the string
        for name, direction in ((button, False), (f"{button}_alt", True)):
            move = kit.move(stance, name)
            if _strikes(move):
                yield Step(move, button, direction)
    for name in SUPERS:
        move = kit.move(stance, name)
        if _strikes(move):
            yield Step(move, "heart_heat", name == "gha")


def trials_of(kit: Kit) -> list[Trial]:
    """Every trial a kit suggests, the short ones first. Some may not hold together (the
    opponent is out before the next blow): `doable` tells."""
    trials: dict[str, Trial] = {}
    away = kit.style_params.get("remote")
    for stance in kit.stances:
        if kit.awakening is not None and stance == kit.awakening.stance:
            continue  # only reached once awakened
        if stance == away and stance != kit.style_params.get("on"):
            continue  # only when the Stand is sent away
        for string in _strings(kit, stance):
            openers = {string[:1], string}
            found = [string] if len(string) > 1 else []
            found += [(*o, ender) for o in openers for ender in _enders(kit, stance, o[-1])]
            for steps in found:
                trial = Trial(stance, steps)
                trials[trial.key] = trial
    return sorted(trials.values(), key=lambda t: (len(t.steps), t.key))


def next_input(run: TrialRun, attacker: Fighter) -> InputFrame:
    """What to press right now to go on with the trial, as soon as it can come out."""
    step, attack = run.trial.steps[run.landed], attacker.attack
    if run.landed == 0:
        ready = attack is None and attacker.can_act()
    else:
        ready = attack is not None and attack.connected
    if not ready:
        return NEUTRAL
    way = attacker.facing if step.direction else Vec2()
    return InputFrame(quantize_8(way.x, way.y, 0.1), frozenset(), {step.button: 1})


def doable(trial: Trial, kits: tuple[Kit, Kit], rules: Rules) -> bool:
    """Whether the blows really hold together against this opponent: the trial is played,
    from a few distances, by hands that press at the first possible frame."""
    bounds = RoundedRect(Rect(0, 0, 480, 270), 20)
    for gap in GAPS:
        spots = Vec2(200, 135), Vec2(200 + gap, 135)
        training = Training(kits, rules, lambda spots=spots: Arena(bounds, spots))
        run = TrialRun(trial)
        attacker = training.match.fighters[0]
        attacker.stance = trial.stance
        for _ in range(TRY_F):
            events = training.step((next_input(run, attacker), NEUTRAL))
            run.update(training.match, events, training.combos[0].live)
            if run.done:
                return True
            if training.match.fighters[0] is not attacker:
                break  # a K.O. put them back in place
    return False


def doable_trials(kits: tuple[Kit, Kit], rules: Rules) -> list[Trial]:
    """The trials of the first kit that work against the second one."""
    return [trial for trial in trials_of(kits[0]) if doable(trial, kits, rules)]


@dataclass
class TrialRun:
    """How far the player is in a trial. Fed every step of the training."""

    trial: Trial
    landed: int = 0  # blows of the trial that landed, in order
    done: bool = False
    _serials: list[int] = field(default_factory=list)
    _last: Attack | None = None  # the last attack started: a bullet lands after its shot

    def update(self, match: Match, events: list[Event], combo_live: bool) -> None:
        """`combo_live`: the opponent is still stuck in what the player started."""
        if self.done:
            return
        attacker, defender = match.fighters
        if attacker.attack is not None:
            self._last = attacker.attack
        attack = self._last
        hit = any(e.kind == "hit" and e.fighter == defender.index and e.value > 0 for e in events)
        if hit and attack is not None and attack.serial not in self._serials:
            if not combo_live or attack.move != self.trial.steps[self.landed].move:
                self.landed, self._serials = 0, []  # out of order: from the top
            if attack.move == self.trial.steps[self.landed].move:
                self.landed += 1
                self._serials.append(attack.serial)
                self.done = self.landed == len(self.trial.steps)
        elif not combo_live and self.landed:
            self.landed, self._serials = 0, []
