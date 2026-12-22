"""The fight screen: reads both players, steps the rounds, draws them; pause and results."""

from __future__ import annotations

import random
import time
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import pygame

from jojo_arena import __version__
from jojo_arena.characters import get_fighter
from jojo_arena.characters.lines import exchange_for
from jojo_arena.combat.ai import CpuPlayer
from jojo_arena.combat.replay import Replay, save_replay
from jojo_arena.combat.rounds import Phase, Rounds
from jojo_arena.combat.rules import load_rules
from jojo_arena.context import GameContext
from jojo_arena.engine import font, music
from jojo_arena.engine.actions import NEUTRAL, InputFrame
from jojo_arena.engine.scene import Scene
from jojo_arena.engine.sprites import shade
from jojo_arena.stages import load_stage
from jojo_arena.stages.base import StageOptions
from jojo_arena.ui import sound_pack, text
from jojo_arena.ui.fight_view import FightView
from jojo_arena.ui.finishes import ToBeContinued, make_finish
from jojo_arena.ui.hud import Hud
from jojo_arena.ui.labels import action_label, menu_key
from jojo_arena.ui.loadout import random_loadout, settle
from jojo_arena.ui.menu import Menu, MenuItem
from jojo_arena.ui.movelist import MoveListPanel
from jojo_arena.ui.music import TBC, fight_track
from jojo_arena.ui.rumble import FightRumble, pad_slots
from jojo_arena.ui.staging import WINNER_HOLD_F, WINNER_SILENT_F, Entrance, typed
from jojo_arena.ui.widgets import DIM, GOLD, WHITE, draw_box, draw_toast, veil

RESULT_MENU_AFTER_F = 120  # the least the victory is left to sink in before the summary
# The last blow lands and "VICTORY" is announced; then the banner gives the screen to the
# winner: the arena dims, it strikes its pose with its Stand and says its line.
WINNER_POSE_AFTER_F = 80
WINNER_LINE_Y = 44  # under the life bars, over the summary
WINNER_LINE_W = 380
TOAST_F = 90
MOUSE_AIM_F = 60  # the mouse aims for a keyboard player if it moved in the last second


# Replays as films: what they linger on, and for how many frames (half of them stepped).
CINEMA_MOMENTS = ("ko", "time_stop", "hha", "clash_win", "guard_break", "cutscene_start")
CINEMA_SLOW_F = {"ko": 90, "time_stop": 50, "hha": 40}
CINEMA_BAR_H = 22  # px of each black bar at its widest


class FightScene(Scene):
    mode = "versus"  # which character select and menu entry this fight comes from

    def __init__(
        self,
        ctx: GameContext,
        rounds_to_win: int = 3,
        fighter_ids: tuple[str, str] = ("mannequin_red", "mannequin_blue"),
        stage_id: str = "cairo_night",
        bots: tuple[bool, bool] = (False, False),
        cpu_level: int = 2,
        stage_options: StageOptions | None = None,
        entrance: bool = False,
    ) -> None:
        super().__init__()
        self.ctx = ctx
        # The fighters walk in, pose and speak before the first round (fights started from
        # the menus ask for it; a replay, a demo or a test goes straight to the round).
        self.wants_entrance = entrance
        self.entrance: Entrance | None = None
        self.stage_options = stage_options or StageOptions()
        self.fighter_ids = fighter_ids
        self.fighter_defs = [get_fighter(i) for i in fighter_ids]
        # What the games give this pair to say (None: nothing): the winner's line, at the end.
        self.exchange = exchange_for(*fighter_ids)
        self.stage = load_stage(stage_id)
        self._music_round = 0  # the round whose music was asked for
        self.rules = load_rules()
        self.rounds_to_win = rounds_to_win
        self.sources = ctx.controls.active_preset.build_sources()
        self.cpu_level = cpu_level
        self.bots = [
            CpuPlayer(cpu_level, seed=i + 1) if bot else None for i, bot in enumerate(bots)
        ]
        self.demo = all(bots)
        if any(bots) and not self.demo:
            self.mode = "vs_cpu"
        self.view = FightView(
            self.stage,
            self.fighter_defs,
            settle(self.fighter_defs, list(ctx.loadouts)),
            ctx.display.internal_size,
        )
        self.view.director.enabled = ctx.settings.camera
        for side, bot in enumerate(self.bots):
            if bot is not None:  # the computer strikes any of its poses, in what it wears
                view = self.view.fighter_views[side]
                poses = random_loadout(view.sprites, random.Random())
                worn = view.loadout
                view.loadout = replace(poses, costume=worn.costume, color=worn.color)
        self.hud = Hud(self.fighter_defs, [view.height for view in self.view.fighter_views])
        players = ctx.controls.active_preset.players
        self.hud.mash_keys = tuple(action_label(p, "light", ctx.inputs) for p in players)
        self.view.pose_keys = tuple(action_label(p, "pose", ctx.inputs) for p in players)
        # The fight in the hands: rumble, and the light bar in the fighter's colour.
        self.rumble = FightRumble(
            ctx.inputs,
            pad_slots(players),
            enabled=ctx.settings.rumble > 0,
            strength=ctx.settings.rumble / 10,
        )
        self.rumble.light_up(tuple(d.color for d in self.fighter_defs))
        self.pause_menu: Menu | None = None
        self.result_menu: Menu | None = None
        self.move_list: MoveListPanel | None = None
        self.paused_by = 0  # the player who paused: the move list shows their character
        self.pads_seen = len(ctx.inputs.pads)  # to notice one unplugged mid-fight
        self.pad_lost = False  # why the fight is paused, said over the menu
        self.stage_id = stage_id
        # Replays: every fight is recorded; a replay given here is played back instead.
        self.playback: Replay | None = None
        self.playback_step = 0
        self.leave_to: Callable[[], Scene] | None = None  # the screen it was picked from
        # A replay watched as a film: the camera closer, the big moments in slow motion
        # between black bars. Only how it is shown: the fight it replays is the same.
        self.cinema = False
        self.slow_f = 0  # frames of slow motion left (the fight steps every other one)
        self.bars = 0.0  # how far the black bars are in, 0..1
        self.toast_f = 0
        self._new_rounds()

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
            self.view.debug = not self.view.debug  # show hit and hurt circles
        if event.type == pygame.KEYDOWN and event.key == pygame.K_c and self.playback is not None:
            self.set_cinema(not self.cinema)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F9 and self.playback is None:
            self._keep_replay()

    # Replays ----------------------------------------------------------------------------

    def set_cinema(self, on: bool) -> None:
        self.cinema = on
        self.view.director.cinema = on
        if not on:
            self.slow_f = 0

    def _cinema_pause(self) -> bool:
        """In slow motion, every other frame shows the moment without moving the fight
        on: True when this frame is one of those (the view still breathes)."""
        self.bars += ((1.0 if self.slow_f > 0 else 0.0) - self.bars) * 0.2
        if not self.cinema or self.slow_f <= 0:
            return False
        self.slow_f -= 1
        if self.slow_f % 2 == 0:
            return False
        self.view.update(self.rounds.match)
        self.hud.update(self.rounds)
        return True

    def _cinema_moments(self, events) -> None:
        """The moments a film would linger on: a heavy blow, a K.O., time stopping, a
        super going off, a clash won."""
        if not self.cinema:
            return
        for event in events:
            big_hit = event.kind == "hit" and event.value >= 80
            if big_hit or event.kind in CINEMA_MOMENTS:
                self.slow_f = max(self.slow_f, CINEMA_SLOW_F.get(event.kind, 36))

    def replay_meta(self) -> dict:
        return {
            "game": __version__,
            "mode": self.mode,
            "fighters": list(self.fighter_ids),
            "stage": self.stage_id,
            "stage_options": self.stage_options.to_data(),
            "rounds_to_win": self.rounds_to_win,
        }

    def build_arena(self):
        """A fresh arena for a round, with the options chosen on the arena screen."""
        return self.stage.build_arena(self.stage_options)

    def replays_dir(self) -> Path:
        return self.ctx.controls_path.parent / "replays"

    def save_replay(self, name: str = "derniere_partie") -> Path | None:
        """Keep the fight so far (not in demos, and not when watching a replay)."""
        if self.demo or self.playback is not None or not self.replay.frames:
            return None
        path = self.replays_dir() / f"{name}.json"
        try:
            save_replay(path, self.replay)
        except OSError:
            return None
        return path

    def _keep_replay(self) -> bool:
        """Save the fight under a name of its own: the next one will not write over it."""
        stamp = time.strftime("%Y%m%d-%H%M%S")
        if self.save_replay(f"replay-{stamp}") is None:
            return False
        self.toast_f = TOAST_F
        return True

    def apply_command(self, command: dict) -> None:
        """A pause-menu command found in a replay (fight variants handle theirs)."""

    def _new_rounds(self) -> None:
        kits = (self.fighter_defs[0].kit, self.fighter_defs[1].kit)
        self.rounds = Rounds(kits, self.rules, self.build_arena, self.rounds_to_win)
        self.pause_menu = None
        self.pad_lost = False
        self.result_menu = None
        self.replay = Replay(self.replay_meta())
        self.finish_scene = None  # the Situation Finish being played
        self.tbc: ToBeContinued | None = None  # the frozen "To Be Continued" picture
        if hasattr(self, "view"):
            self.view.absent.clear()

    # Update -----------------------------------------------------------------------------

    def _pause(self, player: int) -> None:
        self.paused_by = player
        self.pause_menu = Menu(self._pause_items())
        self.rumble.stop()

    def _pad_unplugged(self) -> bool:
        """A pad went away while somebody was playing with one: the fight waits for them."""
        before, self.pads_seen = self.pads_seen, len(self.ctx.inputs.pads)
        if self.pads_seen >= before or self.demo or self.playback is not None:
            return False
        players = self.ctx.controls.active_preset.players
        return any(
            player.device == "gamepad" and bot is None
            for player, bot in zip(players, self.bots, strict=True)
        )

    def update(self) -> None:
        if self.move_list is not None:
            if not self.move_list.handle(self.ctx.read_menu()):
                self.move_list = None
            return
        if self.pause_menu is not None:
            self._update_pause()
            return
        if self.result_menu is not None:
            self._update_result()
            return
        self.toast_f = max(0, self.toast_f - 1)
        self._update_music()
        if self._update_entrance():
            return
        if self.playback is not None:
            menu = self.ctx.read_menu()
            if menu.was_pressed("pause") or menu.was_pressed("back"):
                self._go_to_menu()
                return
            if self._cinema_pause():
                return
        if self._pad_unplugged():
            self.pad_lost = True
            self._pause(0)
            return
        frames = self._read_frames()
        pauser = next((i for i, f in enumerate(frames) if f.was_pressed("pause")), None)
        if not self.demo and pauser is not None:
            self._pause(pauser)
            return
        if self.playback is None:
            self.replay.record((frames[0], frames[1]))
        events = self.rounds.step((frames[0], frames[1]))
        self._cinema_moments(events)
        self.rumble.on_events(events)
        self.on_step(events)
        self.view.on_events(events, self.rounds.match)
        self.hud.on_events(events, self.rounds)
        self.view.update(self.rounds.match)
        self._update_finish()
        self.hud.update(self.rounds)
        won = self.rounds.phase == Phase.MATCH_OVER and self.rounds.phase_f >= WINNER_POSE_AFTER_F
        for side, fighter_view in enumerate(self.view.fighter_views):
            fighter_view.celebrating = won and side == self.rounds.winner
        if won and self.rounds.phase_f == WINNER_POSE_AFTER_F and self.rounds.winner is not None:
            # The winner's moment starts: its voice, if the player's sound pack has it.
            winner = self.fighter_ids[self.rounds.winner]
            loser = self.fighter_ids[1 - self.rounds.winner]
            sound_pack.say(
                sound_pack.line_slot(winner, "victory", loser),
                sound_pack.generic_slot(winner, "win"),
            )
        if self.rounds.phase == Phase.MATCH_OVER and self._summary_due():
            if self.demo or self.playback is not None:
                if self.demo:
                    self._new_rounds()
            else:
                self.save_replay()
                self.result_menu = Menu(self._result_items())

    def _update_music(self) -> None:
        """Each round its music: the fighters' themes in turn, or the arena's."""
        number = getattr(self.rounds, "round_number", 1)  # training: one long round
        if number == self._music_round:
            return
        self._music_round = number
        prefer = getattr(self.ctx.settings, "fight_music", "asbr")
        music.request(fight_track(self.fighter_ids, number, self.stage_id, prefer))

    # The fight ends in style ------------------------------------------------------------

    def _finish_f(self) -> int | None:
        """Frames into the way the fight ends, while it plays (None the rest of the time)."""
        rounds = self.rounds
        finish = getattr(rounds, "finish", None)  # training rounds never end in style
        if finish is None or rounds.phase != Phase.ROUND_OVER:
            return None
        f = rounds.phase_f - finish.start_f
        return f if f >= 0 else None

    def _update_finish(self) -> None:
        f = self._finish_f()
        if f is None:
            self.finish_scene, self.tbc = None, None
            return
        finish = self.rounds.finish
        self.view.director.reset()  # the scene frames itself; the freeze is the whole picture
        if f < finish.length_f:
            if self.finish_scene is None:
                seed = self.rounds.round_number
                self.finish_scene = make_finish(self.view, self.rounds.match, finish, seed)
                if self.finish_scene is not None:
                    self.view.absent.add(finish.loser)  # thrown out of the fight
            if self.finish_scene is not None:
                self.finish_scene.update(f + 1)
        elif self.tbc is not None:
            self.tbc.update()

    def _draw_finish(self, world: pygame.Surface) -> bool:
        """Draw the Situation Finish, or the frozen picture under "To Be Continued".
        False when neither is on (the fight is drawn as usual)."""
        f = self._finish_f()
        if f is None:
            return False
        finish = self.rounds.finish
        if f < finish.length_f:
            if self.finish_scene is None:
                return False
            self.finish_scene.draw(world)
            return True
        if self.tbc is None:
            # The last picture, frozen: the end of the scene, or the knockout itself.
            if self.finish_scene is not None:
                self.finish_scene.draw(world)
            else:
                self.view.draw(world, self.rounds.match)
            self.tbc = ToBeContinued(world)
            # The anime's cliffhanger: its music comes in on the freeze, or silence.
            music.request(TBC if music.has(TBC) else None)
        self.tbc.draw(world)
        return True

    def _update_entrance(self) -> bool:
        """Play the entrance, once, before the first round. True while it is on."""
        if self.wants_entrance and self.entrance is None:
            self.wants_entrance = False
            if not self.demo and self.playback is None:
                self.entrance = Entrance(
                    self.rounds.match.fighters,
                    self.view.fighter_views,
                    self.fighter_ids,
                    self.exchange,
                )
        if self.entrance is None:
            return False
        menu = self.ctx.read_menu()
        skipped = menu.was_pressed("confirm") or menu.was_pressed("pause")
        self.entrance.update()
        self.view.update(self.rounds.match)
        if skipped or self.entrance.done:
            # Over: the match it played on is thrown away, the real one starts untouched.
            self.entrance.finish()
            self.entrance = None
            self._new_rounds()
        return True

    def winner_moment_f(self) -> int:
        """How long the winner has the screen before the summary: its line typed out and
        left to be read, or its pose alone."""
        line = self.winner_line()
        if not line:
            return max(RESULT_MENU_AFTER_F, WINNER_POSE_AFTER_F + WINNER_SILENT_F)
        return WINNER_POSE_AFTER_F + len(line) // 2 + WINNER_HOLD_F

    def _summary_due(self) -> bool:
        """The winner's moment is over, or a player pressed confirm to cut it short."""
        if self.rounds.phase_f >= self.winner_moment_f():
            return True
        skip = self.rounds.phase_f >= RESULT_MENU_AFTER_F and not self.demo
        return skip and self.playback is None and self.ctx.read_menu().was_pressed("confirm")

    def winner_line(self) -> str:
        """What the winner says to this opponent once the fight is over ("": nothing)."""
        winner = self.rounds.winner
        if self.exchange is None or winner is None or self.rounds.phase != Phase.MATCH_OVER:
            return ""
        return self.exchange.victory_line(self.fighter_ids[winner])

    def on_step(self, events: list) -> None:
        """Called with the events of each logic step (training reads them)."""

    def _read_frames(self) -> list[InputFrame]:
        if self.playback is not None:
            # Watching a replay: the recorded inputs, and the recorded menu commands.
            step = self.playback_step
            for command in self.playback.commands.get(step, []):
                self.apply_command(command)
            if step >= len(self.playback.frames):
                return [NEUTRAL, NEUTRAL]
            self.playback_step += 1
            return list(self.playback.frames[step])
        match = self.rounds.match
        frames = []
        mouse = self._mouse_cursor()
        players = self.ctx.controls.active_preset.players
        mouse_player = next((i for i, p in enumerate(players) if p.device == "keyboard"), 0)
        for i, source in enumerate(self.sources):
            frame = source.read(self.ctx.inputs)
            if i == mouse_player and mouse is not None:
                frame = replace(frame, cursor=mouse)
            bot = self.bots[i]
            if bot is not None:
                me = match.fighters[i]
                frame = bot.think(me, match.opponent(me), match.arena.obstacles)
            frames.append(frame)
        return frames

    def _mouse_cursor(self) -> tuple[float, float] | None:
        """Where the mouse points on the arena, if it is being used."""
        inputs = self.ctx.inputs
        if inputs.mouse_idle_f > MOUSE_AIM_F or pygame.display.get_surface() is None:
            return None
        x, y = self.ctx.display.window_to_internal(inputs.mouse_pos)
        width, height = self.ctx.display.internal_size
        if not (0 <= x < width and 0 <= y < height):
            return None  # outside the picture (black bars, another screen)
        return float(x), float(y)

    @property
    def pause_title(self) -> str:
        """Heading of the pause box (training names its settings pages)."""
        return text.PAUSE

    @property
    def pause_width(self) -> int:
        """Width of the pause box: wider for pages with long values."""
        return 230

    def _pause_items(self) -> list[MenuItem]:
        return [
            MenuItem("resume", text.RESUME),
            MenuItem("moves", text.MOVE_LIST),
            MenuItem("restart", text.RESTART),
            MenuItem("change", text.CHANGE_FIGHTERS),
            MenuItem("menu", text.MAIN_MENU),
        ]

    def _update_pause(self) -> None:
        frame = self.ctx.read_menu()
        action = self.pause_menu.handle(frame)
        if action in (("confirm", "resume"), ("back", "")) or frame.was_pressed("pause"):
            self.pause_menu = None
            self.pad_lost = False
        elif action is not None:
            self._pause_action(*action)

    def _pause_action(self, kind: str, key: str) -> None:
        if kind != "confirm":
            return
        if key == "moves":
            self._open_move_list(self.paused_by)
        elif key == "restart":
            self._new_rounds()
        elif key == "change":
            self._change_fighters()
        elif key == "menu":
            self._go_to_menu()

    def _result_items(self) -> list[MenuItem]:
        """The menu after the last round (variants of the fight change it)."""
        return [
            MenuItem("rematch", text.REMATCH),
            MenuItem("keep", text.KEEP_REPLAY),
            MenuItem("change", text.CHANGE_FIGHTERS),
            MenuItem("menu", text.MAIN_MENU),
        ]

    def _update_result(self) -> None:
        self.toast_f = max(0, self.toast_f - 1)
        action = self.result_menu.handle(self.ctx.read_menu())
        if action == ("confirm", "rematch"):
            self._new_rounds()
        elif action == ("confirm", "keep"):
            if self._keep_replay():
                self.result_menu.item("keep").enabled = False  # once is enough
        elif action == ("confirm", "change"):
            self._change_fighters()
        elif action == ("confirm", "menu"):
            self._go_to_menu()

    def _open_move_list(self, index: int) -> None:
        player = self.ctx.controls.active_preset.players[index]
        self.move_list = MoveListPanel(
            self.fighter_defs[index],
            player,
            self.rules,
            text.PLAYER_N.format(n=index + 1),
            self.ctx.inputs,
        )

    def _change_fighters(self) -> None:
        self.rumble.stop()
        from jojo_arena.ui.select_scene import CharacterSelectScene

        self.save_replay()
        self.ctx.scenes.switch(
            CharacterSelectScene(self.ctx, self.mode, cursor=self.fighter_ids[0])
        )

    def _go_to_menu(self) -> None:
        self.rumble.stop()
        from jojo_arena.ui.main_menu import MainMenuScene

        if self.leave_to is not None:
            self.ctx.scenes.switch(self.leave_to())
            return
        self.save_replay()
        self.ctx.scenes.switch(MainMenuScene(self.ctx, cursor=self.mode))

    # Draw -------------------------------------------------------------------------------

    def draw(self, surface: pygame.Surface) -> None:
        # The arena under the camera on `surface`; everything that stays put on screen
        # (HUD, menus, texts) on the display's overlay, drawn over it unmoved.
        display = self.ctx.display
        display.camera = self.view.director.camera
        world, surface = surface, display.begin_overlay()
        finishing = self._draw_finish(world)
        if not finishing:
            self.view.draw(world, self.rounds.match)
        self._draw_winner_moment(world)
        menus_open = self.pause_menu is not None or self.move_list is not None
        announcing = not menus_open and self.entrance is None and not self._winner_has_the_screen()
        if not finishing:
            self.hud.draw(surface, self.rounds, announcements=announcing)
        if self.entrance is not None:
            self.entrance.draw(surface, self.fighter_defs)
        if not menus_open and self.rounds.match.cutscene is None:
            self.draw_overlay(surface)
            if self.playback is not None:
                over = self.playback_step >= len(self.playback.frames)
                template = text.REPLAY_OVER if over else text.REPLAY
                label = template.format(key=menu_key("back", self.ctx.inputs))
                font.draw(surface, label, (surface.get_width() // 2, 38), GOLD, align="center")
                state = text.YES if self.cinema else text.NO
                cinema = text.REPLAY_CINEMA.format(state=state)
                font.draw(surface, cinema, (surface.get_width() // 2, 48), DIM, align="center")
        self._draw_bars(surface)
        draw_toast(surface, text.REPLAY_SAVED, self.toast_f, y=60)
        center = surface.get_width() // 2
        self._draw_winner_line(surface, center)
        if self.pause_menu is not None:
            surface.blit(veil(surface.get_size(), (10, 8, 24, 160)), (0, 0))
            items = len(self.pause_menu.items)
            box = pygame.Rect(0, 0, self.pause_width, 46 + items * 15)
            box.center = (center, surface.get_height() // 2)
            draw_box(surface, box)
            title = self.pause_title
            scale = 2 if font.text_width(title, 2) < box.width - 16 else 1
            font.draw(surface, title, (center, box.y + 8), GOLD, scale=scale, align="center")
            self.pause_menu.draw(surface, center, box.y + 36, spacing=15)
            if self.pad_lost:
                font.draw(surface, text.PAD_LOST, (center, box.y - 14), GOLD, align="center")
        elif self.result_menu is not None:
            self._draw_summary(surface, center)
            box = pygame.Rect(0, 0, 200, 11 + 15 * len(self.result_menu.items))
            box.midtop = (center, 182)
            draw_box(surface, box)
            self.result_menu.draw(surface, center, box.y + 9, spacing=15)
        if self.move_list is not None:
            self.move_list.draw(surface)

    def _draw_bars(self, surface: pygame.Surface) -> None:
        """The film's black bars, sliding in over a moment and out after it."""
        height = round(CINEMA_BAR_H * self.bars)
        if height <= 0:
            return
        width = surface.get_width()
        surface.fill((0, 0, 0), (0, 0, width, height))
        surface.fill((0, 0, 0), (0, surface.get_height() - height, width, height))

    def _draw_winner_line(self, surface: pygame.Surface, center: int) -> None:
        """The winner's line to this opponent, in its color, under the life bars."""
        line = self.winner_line()
        if not line or self.rounds.phase_f < WINNER_POSE_AFTER_F or self.pause_menu is not None:
            return
        rows = font.wrap(line, WINNER_LINE_W)
        width = max(font.text_width(row) for row in rows) + 12
        box = pygame.Rect(0, 0, width, len(rows) * 10 + 7)
        box.midtop = (center, WINNER_LINE_Y)
        draw_box(surface, box)
        color = shade(self.fighter_defs[self.rounds.winner].color, 70)
        shown = typed(line, self.rounds.phase_f - WINNER_POSE_AFTER_F)
        for i, row in enumerate(rows):
            if shown <= 0:
                break
            font.draw(surface, row[:shown], (center, box.y + 4 + i * 10), color, align="center")
            shown -= len(row) + 1  # the space the wrap ate

    def _winner_has_the_screen(self) -> bool:
        rounds = self.rounds
        won = rounds.phase == Phase.MATCH_OVER and rounds.winner is not None
        return won and rounds.match.cutscene is None and rounds.phase_f >= WINNER_POSE_AFTER_F

    def _draw_winner_moment(self, surface: pygame.Surface) -> None:
        """The fight is won: the arena dims and the winner stands out, pose and Stand."""
        rounds = self.rounds
        if not self._winner_has_the_screen():
            return
        strength = (rounds.phase_f - WINNER_POSE_AFTER_F) / 20
        self.view.draw_spotlight(surface, rounds.match.fighters[rounds.winner], strength)

    def _draw_summary(self, surface: pygame.Surface, center: int) -> None:
        """What each of them did over the whole fight, over the rematch menu."""
        stats = self.rounds.stats
        left, right = stats.sides
        box = pygame.Rect(0, 0, 240, 92)
        box.midtop = (center, 84)
        draw_box(surface, box)
        font.draw(surface, text.RESULT_SUMMARY, (center, box.y + 5), GOLD, align="center")
        combo = text.STAT_COMBO_VALUE
        rows = (
            (text.STAT_DAMAGE, str(left.damage), str(right.damage)),
            (
                text.STAT_BEST_COMBO,
                combo.format(hits=left.best_combo_hits, damage=left.best_combo_damage),
                combo.format(hits=right.best_combo_hits, damage=right.best_combo_damage),
            ),
            (text.STAT_BIGGEST_HIT, str(left.biggest_hit), str(right.biggest_hit)),
            (text.STAT_SUPERS, str(left.supers), str(right.supers)),
        )
        for i, (label, a, b) in enumerate(rows):
            y = box.y + 19 + i * 12
            font.draw(surface, label, (center, y), DIM, align="center")
            font.draw(surface, a, (box.x + 8, y), self.fighter_defs[0].color)
            font.draw(surface, b, (box.right - 8, y), self.fighter_defs[1].color, align="right")
        secs = text.STAT_TIME.format(secs=stats.seconds)
        font.draw(surface, secs, (center, box.bottom - 11), WHITE, align="center")

    def draw_overlay(self, surface: pygame.Surface) -> None:
        """Extra layer over the HUD, for fight variants (training)."""
