"""Replays: recorded inputs play the very same fight again."""

import json
import random

import pygame
import pytest
from helpers import OPEN_BOUNDS

from jojo_arena import controls
from jojo_arena.characters import get_fighter
from jojo_arena.combat.arena import Arena
from jojo_arena.combat.replay import (
    Replay,
    frame_from_data,
    frame_to_data,
    load_replay,
    read_header,
    save_replay,
)
from jojo_arena.combat.rounds import Rounds
from jojo_arena.combat.rules import load_rules
from jojo_arena.context import GameContext
from jojo_arena.engine.actions import NEUTRAL, InputFrame, quantize_8
from jojo_arena.engine.display import Display
from jojo_arena.engine.geometry import Vec2
from jojo_arena.engine.input import KEY_SCANCODES, InputManager
from jojo_arena.engine.scene import SceneManager

ACTIONS = ("light", "heavy", "special", "stand", "dash", "guard", "heart_heat", "pose")
RULES = load_rules()


def random_frame(rng):
    pressed = {a: 1 for a in ACTIONS if rng.random() < 0.07}
    held = {a for a in ACTIONS if rng.random() < 0.08} | set(pressed)
    move = rng.choice(((0, 0), (1, 0), (-1, 0), (0, 1), (0.7071, -0.7071)))
    cursor = (rng.uniform(20, 460), rng.uniform(40, 250)) if rng.random() < 0.05 else None
    return InputFrame(move, frozenset(held), pressed, cursor)


def new_rounds():
    kits = (get_fighter("dio_p3").kit, get_fighter("kakyoin").kit)

    def arena():
        return Arena(OPEN_BOUNDS, (Vec2(150, 100), Vec2(250, 100)))

    return Rounds(kits, RULES, arena, 2)


def snapshot(rounds):
    fighters = rounds.match.fighters
    return (
        rounds.round_number,
        tuple(rounds.wins),
        tuple((f.hp, round(f.pos.x, 6), round(f.pos.y, 6), f.state, f.stance) for f in fighters),
    )


def test_frames_survive_the_round_trip():
    rng = random.Random(3)
    for _ in range(200):
        frame = random_frame(rng)
        assert frame_from_data(json.loads(json.dumps(frame_to_data(frame)))) == frame
    assert frame_to_data(NEUTRAL) == 0


def test_a_direction_is_kept_to_its_last_digit():
    """A diagonal cut to 0.7071 sent the fighters a hair elsewhere at each step: after half
    a minute, one blow missed and the replay ended another way."""
    diagonal = InputFrame(quantize_8(1, 1, 0.1), frozenset(), {})
    assert diagonal.move[0] != 0.7071
    assert frame_from_data(json.loads(json.dumps(frame_to_data(diagonal)))) == diagonal


def test_a_replayed_fight_ends_exactly_the_same():
    rng = random.Random(11)
    rounds = new_rounds()
    replay = Replay({"fighters": ["dio_p3", "kakyoin"]})
    for step in range(1500):
        if step % 200 == 0:
            for f in rounds.match.fighters:
                f.hh = RULES.hh_max  # supers and cutscenes come into it too
        frames = (random_frame(rng), random_frame(rng))
        replay.record(frames)
        rounds.step(frames)
    played = snapshot(rounds)
    copy = Replay.from_data(json.loads(json.dumps(replay.to_data())))
    again = new_rounds()
    for step, frames in enumerate(copy.frames):
        if step % 200 == 0:
            for f in again.match.fighters:
                f.hh = RULES.hh_max
        again.step(frames)
    assert snapshot(again) == played


@pytest.fixture
def ctx(tmp_path, monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    config, _ = controls.parse_controls(None)
    context = GameContext(
        Display("test", (480, 270)), InputManager(), SceneManager(), config, tmp_path / "c.json"
    )
    yield context
    pygame.display.quit()


def tap(ctx, key: str):
    code = KEY_SCANCODES[key]
    ctx.inputs.handle_event(pygame.event.Event(pygame.KEYDOWN, scancode=code, key=0, mod=0))
    ctx.inputs.handle_event(pygame.event.Event(pygame.KEYUP, scancode=code, key=0, mod=0))


def steps(ctx, n=1):
    for _ in range(n):
        ctx.inputs.begin_step()
        ctx.scenes.current.update()
        ctx.scenes.apply_pending()
        ctx.scenes.current.draw(ctx.display.surface)


def test_leaving_a_training_session_saves_its_replay_and_it_plays_back(ctx):
    from jojo_arena.ui.replays_scene import replay_scene
    from jojo_arena.ui.training_scene import TrainingScene

    scene = TrainingScene(ctx, fighter_ids=("jotaro_p3", "dio_p3"))
    ctx.scenes.switch(scene)
    ctx.scenes.apply_pending()
    for key in ("J", "J", "K", "L"):
        tap(ctx, key)
        steps(ctx, 20)
    final = snapshot(scene.rounds)
    path = scene.save_replay()
    assert path is not None and path.exists()
    replay = load_replay(path)
    assert replay.meta["mode"] == "training" and len(replay.frames) == 80
    watch = replay_scene(ctx, path)
    watch.set_cinema(False)  # step for step: no slow motion
    ctx.scenes.switch(watch)
    ctx.scenes.apply_pending()
    steps(ctx, 80)
    assert snapshot(watch.rounds) == final


def test_a_replay_watched_as_a_film_ends_the_same_only_later(ctx):
    from jojo_arena.ui.replays_scene import replay_scene
    from jojo_arena.ui.training_scene import TrainingScene

    scene = TrainingScene(ctx, fighter_ids=("jotaro_p3", "dio_p3"))
    ctx.scenes.switch(scene)
    ctx.scenes.apply_pending()
    for key in ("K", "K", "L", "K"):
        tap(ctx, key)
        steps(ctx, 30)
    final = snapshot(scene.rounds)
    path = scene.save_replay()
    watch = replay_scene(ctx, path)
    assert watch.cinema  # a replay is a film by default
    ctx.scenes.switch(watch)
    ctx.scenes.apply_pending()
    shown = 0
    while watch.playback_step < len(watch.playback.frames) and shown < 1000:
        steps(ctx, 1)
        shown += 1
    assert snapshot(watch.rounds) == final
    assert shown >= 120  # it took at least as long as the fight itself


# The Replays screen ---------------------------------------------------------------------


def keep_one(ctx, name, **meta):
    from jojo_arena import __version__

    whole = {
        "game": __version__,
        "mode": "versus",
        "fighters": ["jotaro_p3", "dio_p3"],
        "stage": "cairo_night",
        "rounds_to_win": 1,
        **meta,
    }
    path = ctx.controls_path.parent / "replays" / f"{name}.json"
    save_replay(path, Replay(whole, [(NEUTRAL, NEUTRAL)] * 130))
    return path


def test_the_header_is_read_without_the_fight(tmp_path):
    meta = {"fighters": ["a", "b"], "stage": "somewhere"}
    replay = Replay(meta, [(NEUTRAL, NEUTRAL)] * 70)
    path = tmp_path / "new.json"
    save_replay(path, replay)
    assert read_header(path) == (meta, 70)
    with path.open(encoding="utf-8") as file:  # the fight itself may even be missing
        start = file.read(120)
    path.write_text(start, encoding="utf-8")
    assert read_header(path) == (meta, 70)
    data = replay.to_data()
    del data["steps"]  # as files were written before
    path.write_text(json.dumps(data), encoding="utf-8")
    assert read_header(path) == (meta, 70)


def test_a_replay_cut_short_does_not_stop_the_game(ctx):
    path = keep_one(ctx, "replay-1")
    path.write_text(path.read_text(encoding="utf-8")[:-40], encoding="utf-8")
    scene = open_replays(ctx)
    tap(ctx, "Return")
    steps(ctx, 2)
    assert ctx.scenes.current is scene and scene.entries == []


def open_replays(ctx, cursor=""):
    from jojo_arena.ui.replays_scene import ReplaysScene

    scene = ReplaysScene(ctx, cursor)
    ctx.scenes.switch(scene)
    ctx.scenes.apply_pending()
    return scene


def test_the_replays_screen_without_any(ctx):
    scene = open_replays(ctx)
    assert scene.entries == []
    tap(ctx, "Return")
    steps(ctx, 2)
    assert ctx.scenes.current is scene


def test_the_newest_replay_comes_first_and_broken_files_are_left_out(ctx):
    import os

    old, new = keep_one(ctx, "replay-1"), keep_one(ctx, "replay-2", game="0.0.1")
    os.utime(old, (1000, 1000))
    folder = old.parent
    (folder / "broken.json").write_text("{", encoding="utf-8")
    (folder / "list.json").write_text("[1, 2]", encoding="utf-8")
    (folder / "other.json").write_text('{"format": 1, "meta": {}, "frames": []}', encoding="utf-8")
    scene = open_replays(ctx)
    assert [e.path for e in scene.entries] == [new, old]
    assert scene.entries[0].other_version and not scene.entries[1].other_version
    assert scene.entries[1].seconds == 2
    steps(ctx, 2)


def test_a_replay_is_watched_from_the_list_and_leads_back_to_it(ctx):
    from jojo_arena.ui.fight_scene import FightScene
    from jojo_arena.ui.replays_scene import ReplaysScene

    for i in range(12):  # more than the screen holds
        keep_one(ctx, f"replay-{i:02}")
    scene = open_replays(ctx)
    for _ in range(10):
        tap(ctx, "S")
        steps(ctx)
    picked = scene.entries[10]
    assert scene.top > 0
    tap(ctx, "Return")
    steps(ctx, 3)
    fight = ctx.scenes.current
    assert isinstance(fight, FightScene) and fight.playback is not None
    tap(ctx, "Escape")
    steps(ctx, 2)
    back = ctx.scenes.current
    assert isinstance(back, ReplaysScene) and back.entries[back.cursor] == picked


def test_a_replay_with_a_fighter_this_version_lacks_stays_closed(ctx):
    keep_one(ctx, "replay-1", fighters=["jotaro_p3", "somebody_else"])
    scene = open_replays(ctx)
    assert scene.entries[0].unlisted
    tap(ctx, "Return")
    steps(ctx, 2)
    assert ctx.scenes.current is scene


def test_the_end_of_a_fight_offers_to_keep_its_replay(ctx):
    from jojo_arena.ui.fight_scene import FightScene
    from jojo_arena.ui.menu import Menu

    scene = FightScene(ctx, fighter_ids=("jotaro_p3", "dio_p3"), rounds_to_win=1)
    ctx.scenes.switch(scene)
    ctx.scenes.apply_pending()
    steps(ctx, 30)
    scene.result_menu = Menu(scene._result_items())
    scene.result_menu.select("keep")
    tap(ctx, "Return")
    steps(ctx, 2)
    kept = list(scene.replays_dir().glob("replay-*.json"))
    assert len(kept) == 1 and scene.toast_f > 0
    tap(ctx, "Return")
    steps(ctx, 2)
    assert len(list(scene.replays_dir().glob("replay-*.json"))) == 1
