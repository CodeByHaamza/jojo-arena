"""Training trials: made from each kit, offered only when they can be done, and followed."""

import pygame
import pytest
from helpers import make_duel

from jojo_arena import controls
from jojo_arena.characters import get_fighter, load_roster
from jojo_arena.combat.events import Event
from jojo_arena.combat.rules import load_rules
from jojo_arena.combat.training import Training
from jojo_arena.combat.trials import TrialRun, doable, doable_trials, next_input, trials_of
from jojo_arena.context import GameContext
from jojo_arena.engine.actions import NEUTRAL
from jojo_arena.engine.display import Display
from jojo_arena.engine.input import InputManager
from jojo_arena.engine.scene import SceneManager
from jojo_arena.settings import Settings, parse_settings
from jojo_arena.ui.training_scene import TrainingScene
from jojo_arena.ui.trial_panel import NEXT_F, TrialPanel

RULES = load_rules()
FOE = get_fighter("mannequin_blue").kit
FIGHTERS = [f.id for f in load_roster() if f.selectable]
# Kakyoin's spinning kick sends them far on purpose ("distance is his ground"): the
# emeralds that follow it are for whoever comes back.
SENT_AWAY = {"kakyoin"}


@pytest.mark.parametrize("fighter", FIGHTERS)
def test_every_fighter_has_trials(fighter):
    trials = doable_trials((get_fighter(fighter).kit, FOE), RULES)
    assert len(trials) >= 4
    assert len({t.key for t in trials}) == len(trials)
    lengths = [len(t.steps) for t in trials]
    assert lengths == sorted(lengths) and min(lengths) >= 2


@pytest.mark.parametrize("fighter", FIGHTERS)
def test_a_string_of_light_blows_holds_together(fighter):
    """Tarkus's second blow pushed them out of reach of his third."""
    kit = get_fighter(fighter).kit
    for trial in trials_of(kit):
        if all(step.button == "light" for step in trial.steps) and fighter not in SENT_AWAY:
            assert doable(trial, (kit, FOE), RULES), trial.key


def first_trial(fighter="jotaro_p3"):
    return doable_trials((get_fighter(fighter).kit, FOE), RULES)[0]


def test_a_blow_out_of_order_starts_the_trial_over():
    trial = first_trial()
    match = make_duel("jotaro_p3", "jonathan")
    me, foe = match.fighters
    run = TrialRun(trial)

    def land(move):
        me.start_attack(move, foe.pos)
        run.update(match, [Event("hit", foe.pos, foe.index, 10)], True)

    land(trial.steps[0].move)
    assert run.landed == 1
    run.update(match, [Event("hit", foe.pos, foe.index, 10)], True)  # the same blow again
    assert run.landed == 1
    land(me.kit.move("base", "special"))
    assert run.landed == 0
    land(trial.steps[0].move)
    run.update(match, [], False)  # they got out
    assert run.landed == 0 and not run.done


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


def test_a_trial_picked_in_the_pause_menu_is_played_won_and_kept(ctx, monkeypatch):
    scene = TrainingScene(ctx, fighter_ids=("jotaro_p3", "dio_p3"))
    scene._pause(0)
    item = scene.pause_menu.item("trial")
    assert len(item.values) == len(scene.trials.trials) + 1
    item.index = 1
    scene._pause_action("change", "trial")
    scene.pause_menu = None
    run = scene.trials.run
    fighters = scene.rounds.match.fighters
    fighters[0].pos = fighters[1].pos - fighters[1].facing * -24
    fighters[0].stance = run.trial.stance
    monkeypatch.setattr(
        scene,
        "_read_frames",
        lambda: [next_input(run, fighters[0]) if not run.done else NEUTRAL, NEUTRAL],
    )
    for _ in range(200):
        scene.update()
        scene.draw(ctx.display.surface)
        if run.done:
            break
    assert run.done
    assert ctx.settings.trials == {"jotaro_p3": [run.trial.key]}
    for _ in range(NEXT_F + 2):
        scene.update()
    assert scene.trials.index == 1  # the next one comes on its own
    again = TrainingScene(ctx, fighter_ids=("jotaro_p3", "dio_p3"))
    assert again.trials.done == [run.trial.key]


def test_once_all_are_done_the_last_trial_stays(ctx):
    trials = doable_trials((get_fighter("caesar").kit, FOE), RULES)
    panel = TrialPanel(trials, [t.key for t in trials])
    assert panel.first_left is None
    panel.choose(1)
    panel.run.done = True
    match = Training(
        (get_fighter("caesar").kit, FOE), RULES, lambda: make_duel("caesar", "dio_p3").arena
    ).match
    for _ in range(NEXT_F + 1):
        panel.update(match, [], False)
    assert panel.index == 1 and not panel.run.done


def test_the_trials_won_are_read_back_and_a_damaged_file_is_not():
    assert Settings().to_json()["trials"] == {}
    assert parse_settings({"trials": {"kars": ["a", "b"], "dio_p3": 3}}).trials == {
        "kars": ["a", "b"]
    }
    assert parse_settings({"trials": [1]}).trials == {}
