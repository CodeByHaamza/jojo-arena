"""The replays: the last fight and the ones the player kept, newest first. Picking one
plays it as a film; leaving it comes back here, on the same line.

A replay only holds the players' inputs, so it plays right in the version that recorded
it: one from another version is marked, since a move changed since then may turn the fight
another way.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import pygame

from jojo_arena import __version__
from jojo_arena.characters import load_roster
from jojo_arena.combat.replay import load_replay, read_header
from jojo_arena.context import GameContext
from jojo_arena.engine import audio, font, music
from jojo_arena.engine.scene import Scene
from jojo_arena.stages import load_stage
from jojo_arena.stages.base import StageOptions
from jojo_arena.ui import text
from jojo_arena.ui.backdrop import MenuBackdrop
from jojo_arena.ui.labels import menu_key
from jojo_arena.ui.widgets import DIM, FAINT, GOLD, WHITE, draw_box, draw_hints, draw_wrapped

LAST_FIGHT = "derniere_partie"  # saved after every fight, over the one before
KEPT_MOST = 200  # replays listed at most
BOX = pygame.Rect(16, 34, 448, 208)
ROW_H = 25
VISIBLE = 8
STEPS_PER_S = 60


@dataclass(frozen=True)
class ReplayEntry:
    """One line of the list: what a replay file says about its fight."""

    path: Path
    title: str  # who fought whom
    stage: str  # the arena's name
    mode: str
    seconds: int
    version: str
    saved_at: float
    unlisted: bool = False  # a fighter or an arena this version does not have

    @property
    def last_fight(self) -> bool:
        return self.path.stem == LAST_FIGHT

    @property
    def other_version(self) -> bool:
        return self.version != __version__


def read_entry(path: Path, names: dict[str, str]) -> ReplayEntry | None:
    """What a replay file holds, or None if it is not one (broken, half written...).
    `names`: the roster's, by id."""
    try:
        meta, steps = read_header(path)
        saved_at = path.stat().st_mtime
        first, second = (str(who) for who in meta["fighters"])
        stage = str(meta["stage"])
        mode, version = str(meta.get("mode", "versus")), str(meta.get("game", "?"))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    unlisted = False
    try:
        first, second = names[first], names[second]
        stage = load_stage(stage).name
    except KeyError:
        first, second, stage, unlisted = (
            *(name.upper().replace("_", " ") for name in (first, second, stage)),
            True,
        )
    title = f"{first} {text.VS} {second}"
    seconds = steps // STEPS_PER_S
    return ReplayEntry(path, title, stage, mode, seconds, version, saved_at, unlisted)


def list_replays(folder: Path) -> list[ReplayEntry]:
    """Every replay of the folder that can be read, the newest first."""
    try:
        files = sorted(folder.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    except OSError:
        return []
    names = {fighter.id: fighter.name for fighter in load_roster()}  # read once for all
    entries = (read_entry(path, names) for path in files[:KEPT_MOST])
    return [entry for entry in entries if entry is not None]


def replay_scene(ctx: GameContext, path: Path) -> Scene:
    """The fight a replay was recorded in, fed with its recorded inputs."""
    replay = load_replay(path)
    meta = replay.meta
    fighters = tuple(meta["fighters"])
    # A replay from before arena events existed was played without them.
    recorded = meta.get("stage_options")
    options = StageOptions.from_data(recorded) if recorded else StageOptions(events=False)
    if meta.get("mode") == "training":
        from jojo_arena.ui.training_scene import TrainingScene

        scene = TrainingScene(
            ctx, fighter_ids=fighters, stage_id=meta["stage"], stage_options=options
        )
    else:
        from jojo_arena.ui.fight_scene import FightScene

        scene = FightScene(
            ctx,
            rounds_to_win=meta.get("rounds_to_win", 3),
            fighter_ids=fighters,
            stage_id=meta["stage"],
            stage_options=options,
        )
    scene.playback = replay
    scene.set_cinema(True)  # a replay is watched as a film; C turns it off
    return scene


class ReplaysScene(Scene):
    def __init__(self, ctx: GameContext, cursor: str = "") -> None:
        """`cursor`: the file name (without extension) to start on."""
        super().__init__()
        music.request("menu")
        self.ctx = ctx
        self.backdrop = MenuBackdrop()
        self.folder = ctx.controls_path.parent / "replays"
        self.entries = list_replays(self.folder)
        names = [entry.path.stem for entry in self.entries]
        self.cursor = names.index(cursor) if cursor in names else 0
        self.tick = 0
        self.hints = [
            (menu_key("confirm", ctx.inputs), text.HINT_WATCH),
            (menu_key("back", ctx.inputs), text.HINT_BACK),
        ]

    @property
    def top(self) -> int:
        """The first line shown: the cursor stays in view."""
        last = max(0, len(self.entries) - VISIBLE)
        return min(last, max(0, self.cursor - VISIBLE // 2))

    def update(self) -> None:
        self.tick += 1
        frame = self.ctx.read_menu()
        if frame.was_pressed("back"):
            from jojo_arena.ui.main_menu import MainMenuScene

            audio.play("menu_back")
            self.ctx.scenes.switch(MainMenuScene(self.ctx, cursor="replays"))
            return
        if not self.entries:
            return
        step = frame.presses("down") - frame.presses("up")
        if step:
            self.cursor = (self.cursor + step) % len(self.entries)
            audio.play("menu_move")
        if frame.was_pressed("confirm"):
            self._watch(self.entries[self.cursor])

    def _watch(self, entry: ReplayEntry) -> None:
        if entry.unlisted:
            audio.play("menu_locked")
            return
        try:
            scene = replay_scene(self.ctx, entry.path)
        except (OSError, ValueError, KeyError, TypeError, IndexError):
            # Cut short or damaged further in than its first lines: off the list.
            audio.play("menu_locked")
            self.entries.remove(entry)
            self.cursor = min(self.cursor, max(0, len(self.entries) - 1))
            return
        audio.play("menu_ok")
        scene.leave_to = lambda: ReplaysScene(self.ctx, cursor=entry.path.stem)
        self.ctx.scenes.switch(scene)

    def draw(self, surface: pygame.Surface) -> None:
        self.backdrop.draw(surface, self.tick)
        width, height = surface.get_size()
        font.draw(surface, text.REPLAYS_TITLE, (width // 2, 6), GOLD, scale=2, align="center")
        draw_box(surface, BOX)
        if not self.entries:
            draw_wrapped(surface, text.REPLAYS_EMPTY, (BOX.x + 12, BOX.y + 12), BOX.w - 24)
        top = self.top
        for row, entry in enumerate(self.entries[top : top + VISIBLE]):
            self._draw_row(surface, entry, BOX.y + 7 + row * ROW_H, top + row == self.cursor)
        if top > 0:
            font.draw(surface, "^", (BOX.right - 10, BOX.y + 3), DIM)
        if top + VISIBLE < len(self.entries):
            font.draw(surface, "v", (BOX.right - 10, BOX.bottom - 10), DIM)
        draw_hints(surface, self.hints, (width // 2, height - 14))

    def _draw_row(self, surface: pygame.Surface, entry: ReplayEntry, y: int, on: bool) -> None:
        x = BOX.x + 10
        if on:
            bar = pygame.Surface((BOX.w - 24, ROW_H - 3), pygame.SRCALPHA)
            bar.fill((*GOLD, 34))
            surface.blit(bar, (x - 4, y - 3))
            surface.fill(GOLD, (x - 4, y - 3, 2, ROW_H - 3))
        color = FAINT if entry.unlisted else GOLD if on else WHITE
        font.draw(surface, entry.title, (x + 4, y), color)
        when = time.strftime("%d/%m/%Y %H:%M", time.localtime(entry.saved_at))
        right = BOX.right - 20
        when = text.REPLAY_LAST if entry.last_fight else when
        font.draw(surface, when, (right, y), DIM, align="right")
        minutes, seconds = divmod(entry.seconds, 60)
        details = f"{entry.stage}  {minutes}:{seconds:02d}"
        if entry.mode == "training":
            details += f"  {text.TRAINING}"
        font.draw(surface, details, (x + 4, y + 10), DIM)
        if entry.unlisted or entry.other_version:
            note = text.REPLAY_UNLISTED if entry.unlisted else text.REPLAY_OTHER_VERSION
            note = note.format(version=entry.version)
            font.draw(surface, note, (right, y + 10), FAINT, align="right")
