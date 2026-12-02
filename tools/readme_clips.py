"""Record the README's clips: short scripted moments of a real fight, as animated PNGs.

    python tools/readme_clips.py              # every clip, into docs/media/clips/
    python tools/readme_clips.py emperor      # just one
    python tools/readme_clips.py roster       # the animated roster

Each clip is a fight set up in code: two fighters placed side by side, the buttons each
one presses and when (in steps from the start of the fight), then the frames kept. What
you see is the game itself - the camera, the effects, the HUD - drawn as the window
shows it, at twice the game's size so the pixels stay sharp on the page.
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import pygame  # noqa: E402
from make_apng import write_apng  # noqa: E402

OUT = ROOT / "docs" / "media" / "clips"
SCALE = 2


@dataclass(frozen=True)
class Clip:
    p1: str
    p2: str
    stage: str
    # step -> "action" or "action/dx": what each player presses, and when.
    plan1: dict[int, str] = field(default_factory=dict)
    plan2: dict[int, str] = field(default_factory=dict)
    start: int = 0  # first step kept
    frames: int = 40  # frames kept...
    every: int = 2  # ...one step out of this many
    gap: float = 34.0  # px between the two at the start
    meter: str = "max"  # their Heart Heat at the start: "max", "bar" or "none"
    hp2: int = 0  # player 2's life at the start (0: untouched), for a fight-ending blow


CLIPS = {
    # ORA against MUDA: the two barrages meet and the duel screen takes over.
    "clash": Clip(
        "jotaro_p3",
        "dio_p3",
        "cairo_night",
        {0: "stand", 22: "heavy"},
        {0: "stand", 22: "heavy"},
        start=24,
        frames=45,
        every=3,
        gap=30,
    ),
    # Hol Horse's "Eat this!": the bullets fan out, weave, and the camera rides them in.
    "emperor": Clip(
        "hol_horse",
        "kakyoin",
        "cairo_night",
        {0: "heart_heat"},
        start=26,
        frames=40,
        every=2,
        gap=290,
        meter="bar",
    ),
    # Jonathan's barrage of the Ripple, gold to the last blow.
    "overdrive": Clip(
        "jonathan", "dio_p1", "joestar_mansion", {0: "heavy"}, start=6, frames=34, every=2, gap=32
    ),
    # The 20-meter Emerald Splash: Hierophant lays its threads over the whole arena.
    "web": Clip(
        "kakyoin",
        "dio_p3",
        "cairo_rooftops",
        {0: "heart_heat/1"},
        start=2,
        frames=50,
        every=5,
        gap=60,
    ),
    # The Situation Finish of the rooftops: DIO's kick sends Kakyoin over the edge into
    # the water tower of the next building, his last Emerald Splash breaks the clock, and
    # the picture freezes under "To Be Continued".
    "finish": Clip(
        "dio_p3",
        "kakyoin",
        "cairo_rooftops",
        {0: "heart_heat"},
        start=10,
        frames=84,
        every=6,
        gap=40,
        meter="bar",
        hp2=20,
    ),
    # THE WORLD: time stops, the knives hang in the air, time moves again.
    "time_stop": Clip(
        "dio_p3",
        "jotaro_p3",
        "cairo_bridge",
        {0: "stand", 18: "special", 70: "special/1", 110: "special/1"},
        start=30,
        frames=45,
        every=4,
        gap=110,
    ),
}


def _frame(action: str):
    from jojo_arena.engine.actions import InputFrame

    move = (0.0, 0.0)
    if "/" in action:
        action, dx = action.split("/")
        move = (float(dx), 0.0)
    return InputFrame(move, frozenset(), {action: 1})


def record(name: str, clip: Clip) -> Path:
    from jojo_arena import controls
    from jojo_arena.combat.rounds import Phase
    from jojo_arena.context import GameContext
    from jojo_arena.engine.actions import InputFrame
    from jojo_arena.engine.display import Display
    from jojo_arena.engine.geometry import Vec2
    from jojo_arena.engine.input import InputManager
    from jojo_arena.engine.scene import SceneManager
    from jojo_arena.ui.fight_scene import FightScene

    pygame.init()
    config, _ = controls.parse_controls(None)
    home = Path(tempfile.mkdtemp())
    ctx = GameContext(
        Display("clip", (480, 270)), InputManager(), SceneManager(), config, home / "c.json"
    )
    scene = FightScene(ctx, rounds_to_win=1, fighter_ids=(clip.p1, clip.p2), stage_id=clip.stage)
    ctx.scenes.switch(scene)
    ctx.scenes.apply_pending()
    idle = InputFrame()
    shots: list[pygame.Surface] = []
    t0 = None
    for step in range(4000):
        rounds = scene.rounds
        inputs = [idle, idle]
        # Once it has started, the clip runs on past a knockout: the end of a fight is
        # worth filming too.
        if t0 is not None or (rounds.phase == Phase.FIGHT and rounds.phase_f > 90):
            match = rounds.match
            if t0 is None:
                t0 = step
                a, b = match.fighters
                middle = match.arena.bounds.rect.center
                a.pos = Vec2(middle.x - clip.gap / 2, middle.y + 10)
                b.pos = Vec2(middle.x + clip.gap / 2, middle.y + 10)
                if clip.hp2:
                    b.hp = clip.hp2
                for fighter in match.fighters:
                    if clip.meter != "none":
                        fighter.hh = (
                            scene.rules.hh_max if clip.meter == "max" else scene.rules.hh_bar
                        )
            k = step - t0
            for side, plan in enumerate((clip.plan1, clip.plan2)):
                if k in plan:
                    inputs[side] = _frame(plan[k])
            if k >= clip.start and (k - clip.start) % clip.every == 0:
                shots.append(ctx.display.snapshot(SCALE))
            if len(shots) >= clip.frames:
                break
        scene._read_frames = lambda frames=inputs: frames
        ctx.inputs.begin_step()
        scene.update()
        ctx.scenes.apply_pending()
        ctx.display.end_overlay()
        scene.draw(ctx.display.surface)
    out = OUT / f"{name}.png"
    write_apng(out, shots, delay_ms=round(clip.every * 1000 / 60))
    return out


# The name a fighter goes by (the roster gives the full one).
SHORT = {
    "zeppeli": "ZEPPELI",
    "dio_p1": "DIO",
    "lisa_lisa": "LISA LISA",
    "jotaro_p3": "JOTARO",
    "kakyoin": "KAKYOIN",
    "dio_p3": "DIO",
    "polnareff": "POLNAREFF",
    "avdol": "AVDOL",
    "joseph_p3": "JOSEPH",
    "vanilla_ice": "VANILLA ICE",
    "hol_horse": "HOL HORSE",
    "pet_shop": "PET SHOP",
    "ndoul": "N'DOUL",
}


def roster() -> Path:
    """Every playable fighter breathing in its idle animation, part by part."""
    from jojo_arena.characters import load_parts, load_roster
    from jojo_arena.engine import font
    from jojo_arena.engine.sprites import frame_index
    from jojo_arena.ui.fight_view import FighterView

    pygame.init()
    pygame.display.set_mode((1, 1))
    fighters = [f for f in load_roster() if f.selectable]
    parts = [p for p in load_parts() if any(f.part == p.number for f in fighters)]
    cell, per_row = 64, 10
    rows = []  # (part, fighters of that part)
    for part in parts:
        mine = [f for f in fighters if f.part == part.number]
        for i in range(0, len(mine), per_row):
            rows.append((part if i == 0 else None, mine[i : i + per_row]))
    title_h, name_h = 16, 12
    height = sum((title_h if p else 0) + cell + name_h for p, _ in rows) + 4
    width = per_row * cell
    sheets = {f.id: FighterView(f).sprites for f in fighters}
    frames = []
    for step in range(0, 60, 6):
        picture = pygame.Surface((width, height))
        picture.fill((20, 15, 30))
        y = 2
        for part, mine in rows:
            if part is not None:
                font.draw(picture, part.title.upper(), (4, y + 4), part.colors[0])
                y += title_h
            for i, fighter in enumerate(mine):
                sheet = sheets[fighter.id]
                spec = sheet.spec("idle")
                index = frame_index(spec, step + i * 7) if spec else 0
                image = sheet.frame("idle", "down", False, index)
                x = i * cell + (cell - image.get_width()) // 2
                picture.blit(image, (x, y + cell - image.get_height()))
                label = SHORT.get(fighter.id, fighter.name.split(" ")[0].upper())
                color = fighter.color
                if sum(color) < 260:  # too dark to read on the night background
                    color = tuple(min(255, c + 90) for c in color)
                font.draw(picture, label, (i * cell + cell // 2, y + cell), color, align="center")
            y += cell + name_h
        frames.append(pygame.transform.scale_by(picture, SCALE))
    out = OUT.parent / "roster.png"
    write_apng(out, frames, delay_ms=160)
    return out


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("names", nargs="*", help="clips to record (default: all, and the roster)")
    args = parser.parse_args(argv)
    names = args.names or [*CLIPS, "roster"]
    for name in names:
        out = roster() if name == "roster" else record(name, CLIPS[name])
        print(f"{out.relative_to(ROOT)}: {out.stat().st_size // 1024} Ko")


if __name__ == "__main__":
    main(sys.argv[1:])
