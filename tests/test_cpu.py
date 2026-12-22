"""The computer opponent and the modes it opens: versus the computer, Arcade."""

import pygame
import pytest
from helpers import crate, make_duel

from jojo_arena import controls
from jojo_arena.characters import get_fighter, load_roster
from jojo_arena.combat.ai import LEVELS, CpuPlayer, move_reach
from jojo_arena.combat.bot import SimpleBot
from jojo_arena.combat.fighter import State
from jojo_arena.combat.rounds import Phase, Rounds
from jojo_arena.combat.rules import load_rules
from jojo_arena.context import GameContext
from jojo_arena.engine.actions import InputFrame
from jojo_arena.engine.display import Display
from jojo_arena.engine.geometry import Vec2
from jojo_arena.engine.input import KEY_SCANCODES, InputManager
from jojo_arena.engine.scene import SceneManager
from jojo_arena.stages import load_stage, stage_for_part
from jojo_arena.ui.arcade_scene import (
    BOSS,
    LADDER_LENGTH,
    ArcadeClearScene,
    ArcadeFight,
    ArcadeScene,
    build_ladder,
    ladder_levels,
)
from jojo_arena.ui.fight_scene import FightScene
from jojo_arena.ui.main_menu import MainMenuScene
from jojo_arena.ui.select_scene import CharacterSelectScene
from jojo_arena.ui.setup_scene import SetupScene


def test_harder_levels_see_faster_and_defend_more():
    reactions = [level.reaction_f for level in LEVELS]
    defenses = [level.defend for level in LEVELS]
    assert reactions == sorted(reactions, reverse=True)
    assert defenses == sorted(defenses)


def test_the_computer_knows_how_far_its_moves_reach():
    jotaro = get_fighter("jotaro_p3").kit
    assert move_reach(jotaro.move("stand", "special_alt")) > 60  # Star Finger
    assert move_reach(jotaro.move("base", "light")) < 40
    assert move_reach(jotaro.move("stand", "special")) == 0  # time stop: not a blow
    tar = get_fighter("joseph_p3").kit.move("base", "special")
    assert tar.trap is not None and move_reach(tar) < 60  # a drum swung: as far as the drum
    threads = get_fighter("kakyoin").kit.move("stand", "special_alt")
    assert threads.trap is not None and move_reach(threads) > 200  # only a trap: from anywhere
    grapple = get_fighter("kakyoin").kit.move("base", "special_alt")
    assert grapple.leap and move_reach(grapple) == 0  # it carries him away: not a blow


def test_a_blow_on_the_opponent_s_spot_reaches_no_further_than_its_reach():
    """Bruford's hair from below lands where the opponent stands, but 70 px away at most:
    thrown from across the arena, it struck the empty floor (0 hits in 263 tries)."""
    hair = get_fighter("bruford").kit.move("base", "special_alt")
    assert hair.at_target and move_reach(hair) == hair.reach + hair.radius
    spout = get_fighter("ndoul").kit.move("base", "special")
    assert spout.at_target and spout.reach == 0 and move_reach(spout) > 200  # anywhere


def test_the_computer_guards_or_dodges_what_it_sees_coming():
    match = make_duel("jotaro_p3", "jonathan", p2=(170, 100))
    jotaro, jonathan = match.fighters
    cpu = CpuPlayer(3, seed=4)
    jotaro.start_attack(jotaro.kit.move("base", "heavy"), jonathan.pos)  # a headbutt starts
    answers = [cpu.think(jonathan, jotaro) for _ in range(LEVELS[3].reaction_f + 4)]
    assert any("guard" in a.held or a.was_pressed("dash") for a in answers)
    calm = CpuPlayer(3, seed=4)  # nothing coming: no reason to guard
    jotaro.set_state(State.IDLE)
    answers = [calm.think(jonathan, jotaro) for _ in range(LEVELS[3].reaction_f + 4)]
    assert not any("guard" in a.held for a in answers)


def test_the_computer_keeps_a_counter_super_for_a_blow_coming():
    """Old Joseph's one-bar super is a counter: thrown at an open opponent it catches
    nothing, so the computer keeps it for when it is being struck."""
    match = make_duel("joseph_p3", "jotaro_p3", p1=(150, 100), p2=(172, 100))
    joseph, jotaro = match.fighters
    joseph.hh = match.rules.hh_bar  # one bar: the counter
    jotaro.set_state(State.POSE)  # wide open, and close
    idle = [CpuPlayer(3, seed=s).think(joseph, jotaro) for s in range(300)]
    assert not any(a.was_pressed("heart_heat") for a in idle)
    jotaro.set_state(State.IDLE)
    jotaro.start_attack(jotaro.kit.move("base", "heavy"), joseph.pos)
    answers = []
    for seed in range(40):
        cpu = CpuPlayer(3, seed=seed)
        answers += [cpu.think(joseph, jotaro) for _ in range(LEVELS[3].reaction_f + 2)]
    assert any(a.was_pressed("heart_heat") for a in answers)


def test_the_top_level_beats_the_simple_bot():
    kit = get_fighter("jotaro_p3").kit
    rounds = Rounds((kit, kit), load_rules(), load_stage("cairo_night").build_arena, 1)
    players = (CpuPlayer(3, seed=2), SimpleBot(7))
    for _ in range(60 * 120):
        match = rounds.match
        frames = tuple(players[i].think(f, match.opponent(f)) for i, f in enumerate(match.fighters))
        rounds.step(frames)
        if rounds.phase == Phase.MATCH_OVER:
            break
    assert rounds.winner == 0


# The tricks of each kit -----------------------------------------------------------------


def play(match, cpu, steps, seen=None):
    """The computer plays fighter 0, nobody plays fighter 1. Returns the kinds of events."""
    me, foe = match.fighters
    kinds = []
    for _ in range(steps):
        frame = cpu.think(me, foe, match.arena.obstacles)
        kinds += [event.kind for event in match.step((frame, InputFrame()))]
        if seen is not None:
            seen(me, foe)
    return kinds


def test_the_computer_stops_time_and_strikes_in_it():
    match = make_duel("dio_p3", "jonathan", p1=(200, 130), p2=(290, 130))
    dio, jonathan = match.fighters
    dio.stance = "stand"
    lost = []

    def watch(me, foe):
        if foe.frozen:
            lost.append(foe.hp)

    kinds = play(match, CpuPlayer(3, seed=1), 1500, watch)
    assert "time_stop" in kinds
    assert "hit" in kinds and lost  # what is struck in stopped time lands when it ends


def test_the_computer_awakens_when_it_has_the_room():
    for seed in range(3):
        match = make_duel("kars", "jonathan", p1=(70, 130), p2=(400, 130))
        kars = match.fighters[0]
        kars.hh = kars.kit.awakening.hh_cost
        assert kars.can_awaken
        assert "awaken_start" in play(match, CpuPlayer(3, seed=seed), 240)


def test_the_computer_does_not_awaken_at_arm_s_length():
    match = make_duel("kars", "jonathan", p1=(200, 130), p2=(225, 130))
    kars, jonathan = match.fighters
    kars.hh = kars.kit.awakening.hh_cost
    cpu = CpuPlayer(3, seed=2)
    assert not any(cpu.think(kars, jonathan).was_pressed("power_up") for _ in range(400))


def test_the_computer_does_not_see_who_is_hidden():
    match = make_duel("jotaro_p3", "vanilla_ice", p1=(100, 130), p2=(200, 130))
    jotaro, ice = match.fighters
    cpu = CpuPlayer(3, seed=1)
    cpu.think(jotaro, ice)
    hide = next(
        move for stance in ice.kit.stances.values() for move in stance.moves.values() if move.vanish
    )
    ice.start_attack(hide, jotaro.pos)
    assert ice.vanished
    ice.pos = Vec2(380, 60)
    for _ in range(40):
        seen = cpu._see(ice)
        cpu.memory.append(seen)
    assert seen.hidden and not seen.attacking
    assert (seen.pos - Vec2(200, 130)).length() < 1  # where it was last seen


def test_the_computer_answers_a_blow_with_a_counter():
    countered = 0
    for seed in range(30):
        match = make_duel("jotaro_p3", "jonathan", p1=(170, 100), p2=(200, 100))
        jotaro, jonathan = match.fighters
        cpu = CpuPlayer(3, seed=seed)
        slot = cpu._slot_for(jotaro, lambda m: bool(m.counter))
        assert slot is not None
        jonathan.start_attack(jonathan.kit.move("base", "heavy"), jotaro.pos)
        for _ in range(LEVELS[3].reaction_f + 6):
            match.step((cpu.think(jotaro, jonathan), InputFrame()))
            if jotaro.attack is not None and jotaro.attack.move.counter:
                countered += 1
                break
    assert countered >= 3


@pytest.mark.parametrize("fighter", ["kakyoin", "ndoul"])
def test_the_computer_sends_its_stand_away_and_strikes_from_there(fighter):
    match = make_duel(fighter, "jonathan", p1=(80, 130), p2=(330, 130))
    me = match.fighters[0]
    me.stance = me.style.params["on"]
    struck = []

    def watch(me, foe):
        if me.remote and me.attack is not None:
            struck.append(me.attack.move.name)

    kinds = play(match, CpuPlayer(3, seed=1), 2400, watch)
    assert "remote_start" in kinds and struck


def test_the_computer_throws_what_lies_in_the_arena():
    thrown = 0
    for seed in range(12):
        match = make_duel("tarkus", "speedwagon", p1=(80, 130), p2=(340, 130))
        box = crate(100, 100)
        box.throwable = True
        match.arena.obstacles.append(box)
        kinds = play(match, CpuPlayer(3, seed=seed), 400)
        assert "throw" not in kinds or "pickup" in kinds
        thrown += "throw" in kinds
    assert thrown >= 2


@pytest.mark.parametrize("fighter", ["hol_horse", "mariah"])
def test_the_computer_uses_a_style_key_that_is_a_move(fighter):
    """Mariah never laid Bastet, Hol Horse never spun Emperor: half of what they are."""
    match = make_duel(fighter, "jonathan", p1=(100, 130), p2=(300, 130))
    me = match.fighters[0]
    own = me.kit.move(me.stance, me.style.params["move"])
    used = []
    play(match, CpuPlayer(3, seed=1), 900, lambda me, _: used.append(me.attack and me.attack.move))
    assert own in used


def test_a_vampire_freezes_as_soon_as_it_has_some_blood():
    match = make_duel("dio_p1", "jonathan", p1=(150, 130), p2=(230, 130))
    dio = match.fighters[0]
    stances = set()
    play(match, CpuPlayer(3, seed=1), 900, lambda me, _: stances.add(me.stance))
    assert dio.style.params["on"] in stances


def test_the_computer_uses_every_button_of_a_branching_chain():
    match = make_duel("lisa_lisa", "jonathan", p1=(200, 130), p2=(225, 130))
    lisa, jonathan = match.fighters
    move = next(m for m in lisa.kit.stances["base"].moves.values() if len(m.chains) > 1)
    lisa.start_attack(move, jonathan.pos)
    lisa.attack.connected = True
    cpu = CpuPlayer(3, seed=1)
    pressed = {b for _ in range(200) for b in cpu.think(lisa, jonathan).press_counts}
    assert pressed == {button for button, _ in move.chains}


def test_the_computer_plays_the_same_fight_twice():
    ends = []
    for _ in range(2):
        match = make_duel("dio_p3", "kakyoin")
        bots = CpuPlayer(3, seed=5), CpuPlayer(3, seed=6)
        for _ in range(1500):
            match.step(
                tuple(
                    b.think(f, match.opponent(f), match.arena.obstacles)
                    for b, f in zip(bots, match.fighters, strict=True)
                )
            )
        ends.append([(f.pos.x, f.pos.y, f.hp, f.hh) for f in match.fighters])
    assert ends[0] == ends[1]


def test_the_arcade_ladder_ends_with_the_boss():
    ladder = build_ladder("jonathan", seed=3)
    assert len(ladder) == LADDER_LENGTH and ladder[-1] == BOSS
    assert "jonathan" not in ladder and len(set(ladder)) == len(ladder)
    selectable = {f.id for f in load_roster() if f.selectable}
    assert set(ladder) <= selectable
    assert build_ladder(BOSS, seed=3)[-1] != BOSS  # DIO does not fight himself
    assert ladder_levels(1, 6) == [0, 0, 1, 1, 2, 2]
    assert ladder_levels(3, 6) == [2, 2, 3, 3, 3, 3]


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


def keys(ctx, *names: str):
    for name in names:
        code = KEY_SCANCODES[name]
        ctx.inputs.handle_event(pygame.event.Event(pygame.KEYDOWN, scancode=code, key=0, mod=0))
        ctx.inputs.handle_event(pygame.event.Event(pygame.KEYUP, scancode=code, key=0, mod=0))
        ctx.inputs.begin_step()
        ctx.scenes.current.update()
        ctx.scenes.apply_pending()
        ctx.scenes.current.draw(ctx.display.surface)


def start(ctx, scene):
    ctx.scenes.switch(scene)
    ctx.scenes.apply_pending()
    return scene


def test_versus_the_computer_from_the_menu(ctx):
    start(ctx, MainMenuScene(ctx, cursor="vs_cpu"))
    keys(ctx, "Return")
    select = ctx.scenes.current
    assert isinstance(select, CharacterSelectScene) and select.mode == "vs_cpu"
    assert select.side_label(1) == "IA"
    keys(ctx, "Return", "Return", "Right", "Return")  # P1 and its pose; the computer
    keys(ctx, "Return")  # the arena
    setup = ctx.scenes.current
    assert isinstance(setup, SetupScene) and setup.cpu
    setup.menu.select("level")
    keys(ctx, "Right")  # a level up, remembered
    assert ctx.settings.cpu_level == 2
    setup.menu.select("fight")
    keys(ctx, "Return")
    fight = ctx.scenes.current
    assert isinstance(fight, FightScene) and fight.mode == "vs_cpu"
    assert fight.bots[0] is None and isinstance(fight.bots[1], CpuPlayer)
    assert fight.bots[1].level == LEVELS[2]


def test_arcade_from_the_menu_to_the_ending(ctx):
    start(ctx, MainMenuScene(ctx, cursor="arcade"))
    keys(ctx, "Return", "Return", "Return")  # Arcade, the first fighter, its pose
    ladder = ctx.scenes.current
    assert isinstance(ladder, ArcadeScene) and ladder.index == 0
    keys(ctx, "Return")
    fight = ctx.scenes.current
    assert isinstance(fight, ArcadeFight) and fight.rounds_to_win == 2
    opponent = get_fighter(ladder.ladder[0])
    assert fight.stage_id == stage_for_part(opponent.part)
    fight.rounds.winner = 1
    assert [i.key for i in fight._result_items()] == ["retry", "menu"]
    fight.rounds.winner = 0
    assert [i.key for i in fight._result_items()] == ["next", "menu"]
    following = ladder.advanced()
    assert isinstance(following, ArcadeScene) and following.index == 1
    last = ArcadeScene(ctx, ladder.player_id, ladder.ladder, LADDER_LENGTH - 1)
    assert last.final and isinstance(last.advanced(), ArcadeClearScene)
    start(ctx, last.advanced())
    keys(ctx, "Return")
    assert isinstance(ctx.scenes.current, MainMenuScene)


@pytest.mark.parametrize(("fighter", "zoner"), [("jotaro_p3", False), ("hol_horse", True)])
def test_only_a_zoner_fights_from_afar(fighter, zoner):
    match = make_duel(fighter, "jonathan", p1=(80, 130), p2=(300, 130))
    me = match.fighters[0]
    near = []
    play(match, CpuPlayer(3, seed=2), 600, lambda me, foe: near.append((foe.pos - me.pos).length()))
    assert CpuPlayer._far_moves(me) >= 3 if zoner else CpuPlayer._far_moves(me) < 2
    assert min(near) < 60 or zoner


def test_a_cooldown_does_not_turn_a_zoner_into_a_brawler():
    me = make_duel("hol_horse", "jonathan").fighters[0]
    before = CpuPlayer._far_moves(me)
    for move in me.kit.stances[me.stance].moves.values():
        me.cooldowns[move] = 60
    assert CpuPlayer._far_moves(me) == before


def test_the_computer_varies_after_a_blow_that_failed():
    match = make_duel("jotaro_p3", "jonathan", p1=(150, 100), p2=(172, 100))
    me, foe = match.fighters
    cpu = CpuPlayer(3, seed=1)

    def share():
        picks = [cpu._best_slot(me, 22, ranged=False) for _ in range(2000)]
        return picks.count(("heavy", False)) / len(picks)

    fresh = share()
    me.start_attack(me.kit.move(me.stance, "heavy"), foe.pos, slot="heavy")
    foe.pos = Vec2(400, 200)
    for _ in range(60):
        cpu._watch_own_blow(me)
        match.step((InputFrame(), InputFrame()))
    assert cpu.stale == ("heavy", False)
    assert share() < fresh * 0.6
