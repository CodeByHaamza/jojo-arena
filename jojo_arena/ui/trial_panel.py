"""The trial being played in training: its blows as keys to press, one lit after the other
as they land, over the arena. What counts as landed is decided by combat/trials.py."""

from __future__ import annotations

from collections.abc import Callable

import pygame

from jojo_arena.combat.events import Event
from jojo_arena.combat.match import Match
from jojo_arena.combat.trials import Trial, TrialRun
from jojo_arena.engine import audio, font
from jojo_arena.ui import text
from jojo_arena.ui.widgets import DIM, GOLD, WHITE, draw_cap

TITLE_Y, KEYS_Y, NAME_Y = 34, 45, 60
NEXT_F = 100  # a trial done stays up this long before the next one comes
GAP = 11  # between two blows, for the ">"
DONE = (120, 220, 130)


class TrialPanel:
    """Every trial of the fighter, which ones are done, and the one being played."""

    def __init__(self, trials: list[Trial], done: list[str]) -> None:
        self.trials = trials
        self.done = [trial.key for trial in trials if trial.key in done]
        self.index: int | None = None  # None: no trial, a free training
        self.run: TrialRun | None = None
        self.won_f = 0

    def choose(self, index: int | None) -> None:
        self.index = index
        self.run = None if index is None else TrialRun(self.trials[index])
        self.won_f = 0

    @property
    def first_left(self) -> int | None:
        """The first trial still to do after the current one (None: all are done)."""
        start = 0 if self.index is None else self.index + 1
        order = [*range(start, len(self.trials)), *range(start)]
        return next((i for i in order if self.trials[i].key not in self.done), None)

    def names(self) -> list[str]:
        """For the pause menu: "NO", then each trial by its number and whether it is done."""
        total = len(self.trials)
        labels = [
            f"{n}/{total}" + (f" {text.TRIAL_DONE_MARK}" if trial.key in self.done else "")
            for n, trial in enumerate(self.trials, start=1)
        ]
        return [text.NO, *labels]

    def update(self, match: Match, events: list[Event], combo_live: bool) -> bool:
        """Follows the fight. True on the step the trial is won."""
        if self.run is None:
            return False
        if self.run.done:
            self.won_f += 1
            if self.won_f >= NEXT_F:
                following = self.first_left
                self.choose(self.index if following is None else following)
            return False
        self.run.update(match, events, combo_live)
        if not self.run.done:
            return False
        key = self.run.trial.key
        if key not in self.done:
            self.done.append(key)
        audio.play("menu_ok")
        return True

    # Draw -------------------------------------------------------------------------------

    def draw(
        self, surface: pygame.Surface, stance: str, labels: dict[str, str], key_of: Callable
    ) -> None:
        """`stance`: the one the player is in; `labels`: the stances' names;
        `key_of(button, direction)`: what the player's own device calls it."""
        if self.run is None:
            return
        center, trial = surface.get_width() // 2, self.run.trial
        title = text.TRIAL_N.format(n=self.index + 1, total=len(self.trials), done=len(self.done))
        if self.run.done:
            title = text.TRIAL_WON if self.first_left is not None else text.TRIAL_ALL_WON
        color = DONE if self.run.done else GOLD
        font.draw(surface, title, (center, TITLE_Y), color, align="center")

        keys = [key_of(step.button, step.direction) for step in trial.steps]
        width = sum(font.text_width(key) + 6 for key in keys) + GAP * (len(keys) - 1)
        x = center - width // 2
        for i, key in enumerate(keys):
            if i:
                font.draw(surface, ">", (x + 3, KEYS_Y + 1), DIM)
                x += GAP
            cap = draw_cap(surface, key, (x, KEYS_Y))
            if i < self.run.landed:
                pygame.draw.rect(surface, DONE, (x, KEYS_Y, cap, 12), 1)
            elif i == self.run.landed:
                pygame.draw.rect(surface, GOLD, (x, KEYS_Y, cap, 12), 1)
            x += cap

        needs_stance = self.run.landed == 0 and stance != trial.stance
        if self.run.done:
            return
        if needs_stance:
            name = labels.get(trial.stance, trial.stance.upper())
            line = text.TRIAL_STANCE.format(key=key_of("stand", False), stance=name)
            font.draw(surface, line, (center, NAME_Y), DIM, align="center")
            return
        move = trial.steps[self.run.landed].move
        font.draw(surface, move.label or move.name.upper(), (center, NAME_Y), WHITE, align="center")
