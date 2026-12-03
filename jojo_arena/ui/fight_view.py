"""Draws a Match: arena, fighters, projectiles and impact effects."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, replace

import pygame

from jojo_arena.characters import FighterDef
from jojo_arena.combat.events import Event
from jojo_arena.combat.fighter import Fighter, State
from jojo_arena.combat.match import Match
from jojo_arena.engine import audio, font
from jojo_arena.engine.effects import blit_glow, blit_shadow, radial_glow
from jojo_arena.engine.geometry import Vec2
from jojo_arena.engine.sprites import (
    AnimSpec,
    PlaceholderSprites,
    SheetSprites,
    frame_index,
    shade,
    sprite_direction,
)
from jojo_arena.paths import SPRITES_DIR
from jojo_arena.stages.base import StageDef
from jojo_arena.ui import sfx, sound_pack, sounds, text, vfx
from jojo_arena.ui.cutscenes import make_cutscene
from jojo_arena.ui.duel_view import DuelScreen
from jojo_arena.ui.fight_camera import FightCamera
from jojo_arena.ui.loadout import Loadout, outfit_sheet, resolve_loadout
from jojo_arena.ui.widgets import draw_cap

OUTLINE = (23, 18, 31)
FLESH, FLESH_LIGHT = (214, 128, 120), (246, 196, 180)  # a body moving where it should not
MOUND = (112, 102, 98)  # the floor heaving over something under it
AWAKEN_F = 70  # how long the mask hangs over whoever awakened
STAND_ALPHA = 215  # Stands look a little spectral
STAND_FLOAT = 6  # Stands hover this many pixels above the ground

# When a sheet lacks an animation, show the closest one that exists.
ANIM_FALLBACKS = {
    "kick": "light",
    "kick_high": "kick",
    "uppercut": "heavy",
    "headbutt": "heavy",
    "sweep": "kick",
    "leap": "dash",
    "counter": "guard",
    "grab": "special",
    "tackle": "dash",
    "special_alt": "special",
    "gha": "hha",
    "special": "heavy",
    "heavy": "light",
    "light": "idle",
    "hha": "special",
    "pose": "idle",
    "guard": "idle",
    "hurt": "idle",
    "ko": "hurt",
    "dash": "walk",
    "walk": "idle",
    "switch": "pose",
    "breathe": "idle",
}
STATE_ANIMS = {
    State.IDLE: "idle",
    State.WALK: "walk",
    State.GUARD: "guard",
    State.BLOCKSTUN: "guard",
    State.GUARD_BROKEN: "hurt",
    State.DASH: "dash",
    State.POSE: "pose",
    State.SWITCH: "switch",
    State.BREATHE: "breathe",
    State.CLASH: "light",
    State.HITSTUN: "hurt",
    State.KO: "ko",
}


TRAIL_LEN = 16  # steps of a curving shot's path drawn behind it
BULLET_TRAIL = (255, 196, 90)  # a bullet's trail: hot brass


def sun_amount(match: Match) -> float:
    """How bright the dawn is: the windows start to glow a few seconds before the sun
    comes in, then it rises to full light in a second."""
    after, now = match.arena.sun_after_f, match.tick
    if now >= after:
        return min(1.0, 0.4 + 0.6 * (now - after) / 60)
    lead = 300
    return max(0.0, 0.3 * (now - (after - lead)) / lead)


# A body under a status effect takes its colour (added to the sprite, so it reads at
# any distance): fire warms it, cold drains it, a current flickers over it. Kept low:
# added light saturates a pale sprite into one flat colour, and then nobody can tell
# who is on fire.
STATUS_TINTS = {
    "burn": (48, 16, 0, 0),
    "chill": (14, 38, 64, 0),
    "shock": (26, 20, 0, 0),
    "magnet": (24, 0, 34, 0),
}


def status_tint(fighter: Fighter) -> tuple[int, int, int, int] | None:
    """The tint of the statuses on this body, pulsing with what is left of them."""
    names = fighter.statuses.active
    if not names:
        return None
    red = green = blue = 0
    for name in names:
        tint = STATUS_TINTS.get(name)
        if tint is None:
            continue
        beat = 0.6 if name == "shock" and (fighter.statuses.frames(name) // 3) % 2 else 1.0
        red, green, blue = (
            min(255, red + round(tint[0] * beat)),
            min(255, green + round(tint[1] * beat)),
            min(255, blue + round(tint[2] * beat)),
        )
    return (red, green, blue, 0) if red or green or blue else None


class FighterView:
    def __init__(
        self, fighter_def: FighterDef, loadout: Loadout | None = None, only: tuple[str, ...] = ()
    ) -> None:
        """`only`: load just these animations of each sheet (a menu's idle and poses)."""
        self.fighter_def = fighter_def
        self.pounded = False  # under a barrage right now (softer hit flashes)
        # The outfit picked: a costume is another sheet, a colour is that sheet repainted.
        loadout = loadout or Loadout()
        if loadout.costume not in fighter_def.costumes:
            loadout = replace(loadout, costume="")
        sheet = None
        name = outfit_sheet(fighter_def, loadout)
        if name:
            base = SPRITES_DIR / name
            sheet = SheetSprites.load(
                base.with_suffix(".png"),
                base.with_suffix(".toml"),
                fighter_def.palette or None,
                color=loadout.color,
                only=only,
            )
        self.sprites = sheet or PlaceholderSprites(fighter_def.color)
        # The Stand goes with it: the colour of its own that the fighter's colour names.
        worn = self.sprites.colors.get(loadout.color)
        stand_color = worn.stand if worn is not None else ""
        # Effects happen at chest height, not on the ground; labels go over the head.
        self.chest = Vec2(0, -self.sprites.chest)
        self.height = self.sprites.height
        self.shadow = (round(14 + self.height * 0.25), 7)
        self.stand: SheetSprites | None = None
        self.stands: dict[str, SheetSprites] = {}
        # A stance that changes the body itself: its own sheet.
        self.bodies: dict[str, SheetSprites] = {}
        for stance, name in fighter_def.body_sprites.items():
            base = SPRITES_DIR / name
            self.bodies[stance] = SheetSprites.load(
                base.with_suffix(".png"),
                base.with_suffix(".toml"),
                fighter_def.palette or None,
                only=only,
            )
        self.throw_f = 0  # frames left of the Stand's throw pose (view only)
        if fighter_def.stand_sprite:
            base = SPRITES_DIR / fighter_def.stand_sprite
            self.stand = SheetSprites.load(
                base.with_suffix(".png"), base.with_suffix(".toml"), color=stand_color, only=only
            )
        for stance, sheet in fighter_def.stand_sprites.items():
            base = SPRITES_DIR / sheet
            self.stands[stance] = SheetSprites.load(
                base.with_suffix(".png"), base.with_suffix(".toml"), color=stand_color, only=only
            )
        self.stand = self.stand or next(iter(self.stands.values()), None)
        # The poses picked on the select screen (the sheet's first ones by default).
        self.loadout = resolve_loadout(self.sprites, loadout)
        # Showing off (an entrance, a fight just won): standing free, it strikes its pose,
        # its Stand out beside it even when it was called back.
        self.celebrating = False
        self.celebrate_f = 0

    @staticmethod
    def resolve(sprites, anim: str) -> tuple[str, AnimSpec]:
        name = anim
        while sprites.spec(name) is None:
            if name in ANIM_FALLBACKS:
                name = ANIM_FALLBACKS[name]
            elif "_" in name:
                name = name.rsplit("_", 1)[0]  # a variant ("special_splash") plays its family
            else:
                break
        if sprites.spec(name) is None and sprites.spec("idle") is not None:
            name = "idle"  # an animation nobody planned for: never crash, stand still
        return name, sprites.spec(name) or AnimSpec(name, 1)

    def body_sheet(self, fighter: Fighter):
        """The sheet this body is drawn from: another one once he has become something
        else (Kars in his Ultimate form)."""
        return self.bodies.get(fighter.stance, self.sprites)

    def current_frame(self, fighter: Fighter, sprites=None) -> pygame.Surface:
        """The fighter's frame; with `sprites`, the same animation from another sheet."""
        own = self.body_sheet(fighter)
        sprites = sprites or own
        phase = None
        if (
            fighter.state == State.ATTACK
            and fighter.attack is not None
            and not (fighter.remote and self.stand is None and sprites is own)
        ):
            anim = fighter.attack.move.anim
            phase = fighter.attack.phase_info()
        elif fighter.remote and sprites is own:
            anim = "idle"  # its Stand strikes far away: the user stays where it sits
        elif self.posing(fighter):
            anim = self.pose_anim(fighter)
        else:
            anim = STATE_ANIMS.get(fighter.state, "idle")
            hands_free = fighter.kit.prop_hold == "hair"  # his hair holds it for him
            if (
                fighter.carrying is not None
                and sprites is own
                and self.stand is None
                and not hands_free
            ):
                anim = "carry"  # nothing else to hold it: he holds it, both hands up
        name, spec = self.resolve(sprites, anim)
        attack = fighter.attack
        rushing = attack is not None and attack.move.hits > 1 and attack.active
        if fighter.state == State.CLASH or rushing:
            # Rapid-fire punches, alternating between the two "extended" frames.
            index = min(spec.frames - 1, 1 + (fighter.state_f // 3) % 2)
        else:
            index = frame_index(spec, fighter.state_f, phase)
        direction, flip = sprite_direction(fighter.facing.x, fighter.facing.y)
        image = sprites.frame(name, direction, flip, index)
        if fighter.state in (State.HITSTUN, State.GUARD_BROKEN) and fighter.state_f < 3:
            image = image.copy()
            if self.pounded:
                # Under a barrage: a lighter flinch, not a white body all the way through.
                image.fill((70, 60, 50, 0), special_flags=pygame.BLEND_RGB_ADD)
            else:
                image.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGB_MAX)
        elif fighter.iced_f > 0:
            # Frozen solid: an icy blue, glinting.
            image = image.copy()
            image.fill((60, 110, 160, 0), special_flags=pygame.BLEND_RGB_ADD)
            if (fighter.iced_f // 6) % 2 == 0:
                image.fill((30, 30, 30, 0), special_flags=pygame.BLEND_RGB_ADD)
        elif fighter.possessed_f > 0 and (fighter.possessed_f // 4) % 2 == 0:
            # Steered from inside: the Stand's green, or the flush of a body in there.
            image = image.copy()
            flush = (70, 10, 0, 0) if fighter.host else (0, 70, 30, 0)
            image.fill(flush, special_flags=pygame.BLEND_RGB_ADD)
        elif tint := status_tint(fighter):
            image = image.copy()
            image.fill(tint, special_flags=pygame.BLEND_RGB_ADD)
        return image

    def posing(self, fighter: Fighter) -> bool:
        """Striking a pose: the Pose key held, or the fight just won."""
        return fighter.state == State.POSE or (self.celebrating and fighter.state == State.IDLE)

    def pose_anim(self, fighter: Fighter) -> str:
        """The animation the Pose key plays: the pose struck with the Stand when it is out
        and there is one, else the pose struck alone, else the generic pose."""
        showing = self.celebrating and fighter.state == State.IDLE and self.stand is not None
        if self.loadout.stand_pose and (showing or self.stand_presence(fighter) > 0):
            return f"pose_{self.loadout.stand_pose}"
        return f"pose_{self.loadout.pose}" if self.loadout.pose else "pose"

    # The Stand ---------------------------------------------------------------------------

    def use_stance(self, fighter: Fighter) -> None:
        """Several helpers: show the one this stance calls in (the next one while
        switching, so the arriving one is the one fading in)."""
        if not self.stands:
            return
        switching = fighter.state == State.SWITCH
        wanted = fighter.switch_target if switching else fighter.stance
        self.stand = self.stands.get(wanted, self.stand)

    def stand_presence(self, fighter: Fighter) -> float:
        """0 = no Stand on screen, 1 = fully out (it fades in and out while switching)."""
        if self.stand is None:
            return 0.0
        if fighter.state == State.SWITCH:
            t = fighter.state_f / max(1, fighter.rules.stance_switch_f)
            coming_out = fighter.switch_target != next(iter(fighter.kit.stances))
            return t if coming_out else 1 - t
        attack = fighter.attack
        if fighter.state == State.ATTACK and attack is not None and attack.move.stand_flash:
            return 1.0  # it surges out for this one blow
        if fighter.carrying is not None or self.throw_f > 0:
            return 1.0  # the Stand holds (or throws) a prop, even when called back
        if fighter.aura_active:
            return 1.0
        if self.celebrating and fighter.state == State.IDLE and self.loadout.stand_pose:
            return min(1.0, self.celebrate_f / 12)  # it comes out to pose with its user
        return 0.0

    def stand_draw_spot(self, fighter: Fighter) -> Vec2:
        """Where the Stand is drawn: the spot the simulation uses for hits on it, except
        while its user strikes a pose with it, when it stands where that pose puts it (on
        screen only: the hit boxes do not move)."""
        anim = self.pose_anim(fighter) if self.posing(fighter) else ""
        info = self.sprites.poses.get(anim.removeprefix("pose_")) if anim else None
        if info is None or not info.stand:
            return fighter.stand_spot()
        ahead, aside = info.stand_offset
        facing = fighter.facing
        # In profile the sprite is mirrored: "aside" stays on the same side of the screen
        # (towards the viewer), so a Stand behind does not jump in front when its user
        # turns round.
        profile = abs(facing.x) >= abs(facing.y)
        beside = Vec2(0, 1) if profile else Vec2(-facing.y, facing.x)
        return fighter.pos + facing * ahead + beside * aside

    def _stand_pose(self, fighter: Fighter, anim: str, index: int) -> pygame.Surface:
        name, spec = self.resolve(self.stand, anim)
        direction, flip = sprite_direction(fighter.facing.x, fighter.facing.y)
        return self.stand.frame(name, direction, flip, min(index, spec.frames - 1))

    def draw_stand(self, surface: pygame.Surface, fighter: Fighter, tick: int) -> None:
        presence = self.stand_presence(fighter)
        if presence <= 0:
            return
        pos = self.stand_draw_spot(fighter)
        lift = STAND_FLOAT + round(math.sin(tick * 0.08) * 1.5)
        chest = pos + Vec2(0, -self.stand.chest - lift)
        aura = tuple(round(c * 0.45 * presence) for c in self.fighter_def.aura)
        blit_glow(surface, radial_glow(26, aura), chest)
        if self.throw_f > 0:
            image = self._stand_pose(fighter, "heavy", 2).copy()  # the throw
        elif (
            fighter.carrying is not None
            and fighter.state != State.ATTACK
            and fighter.kit.prop_hold == "hands"
        ):
            image = self._stand_pose(fighter, "carry", 0).copy()  # holding it up
        else:
            image = self.current_frame(fighter, self.stand).copy()
        image.set_alpha(round(STAND_ALPHA * presence))
        ax, ay = self.stand.anchor
        _, flip = sprite_direction(fighter.facing.x, fighter.facing.y)
        if flip:
            ax = image.get_width() - 1 - ax
        surface.blit(image, (round(pos.x) - ax, round(pos.y) - ay - lift))

    def draw_aura(self, surface: pygame.Surface, fighter: Fighter, tick: int) -> None:
        """Additive light behind the body: Stand aura, stance switch, Résolution."""
        body = fighter.pos + self.chest
        aura = self.fighter_def.aura
        if fighter.aura_active or fighter.state == State.SWITCH:
            pulse = 0.75 + 0.15 * math.sin(tick * 0.2)
            if fighter.state == State.SWITCH:
                pulse = 0.4 + 0.6 * fighter.state_f / max(1, fighter.rules.stance_switch_f)
            # With a visible Stand the user's own aura stays discreet.
            radius = 18 if self.stand is not None else 30
            if self.stand is not None:
                pulse *= 0.5
            blit_glow(surface, radial_glow(radius, tuple(round(c * pulse) for c in aura)), body)
        if fighter.state == State.POSE:
            for i in range(4):
                rise = (tick * 0.6 + i * 9) % 36
                x = fighter.pos.x + math.sin(i * 2.1 + tick * 0.05) * 10
                glow = radial_glow(3, tuple(round(c * (1 - rise / 36)) for c in aura))
                blit_glow(surface, glow, (x, fighter.pos.y - 6 - rise))
        if fighter.in_resolve:
            pulse = 0.25 + 0.15 * math.sin(tick * 0.25)
            blit_glow(surface, radial_glow(14, (round(255 * pulse), 20, 20)), fighter.pos)

    @staticmethod
    def lift(fighter: Fighter) -> float:
        """How high a leaping fighter is above the ground (its shadow stays down)."""
        attack = fighter.attack
        if fighter.state != State.ATTACK or attack is None or attack.dest is None:
            return 0.0
        if attack.phase != 0 or attack.move.leap_height <= 0:
            return 0.0
        t = (attack.frame + 1) / max(1, attack.move.startup_f)
        return math.sin(math.pi * min(1.0, t)) * attack.move.leap_height

    def draw(self, surface: pygame.Surface, fighter: Fighter, tick: int) -> None:
        self.draw_aura(surface, fighter, tick)
        image = self.current_frame(fighter)
        ax, ay = self.body_sheet(fighter).anchor
        ay += round(self.lift(fighter))
        _, flip = sprite_direction(fighter.facing.x, fighter.facing.y)
        if flip:
            ax = image.get_width() - 1 - ax
        trail = None
        if fighter.invincible and fighter.state == State.DASH:
            trail = fighter.dash_dir * fighter.rules.dash_speed
        elif fighter.buff is not None and fighter.buff.afterimages:
            if fighter.walk_dir.length_sq():
                trail = fighter.walk_dir * fighter.walk_speed()
            elif fighter.state == State.ATTACK:
                trail = fighter.facing * 1.5
        if trail is not None:
            # Afterimages trailing behind a dash, or behind a body moving too fast to see.
            ghost = image.copy()
            ghost.fill((*self.fighter_def.aura, 0), special_flags=pygame.BLEND_RGB_MAX)
            ghost.set_alpha(70)
            for back in (6, 3):
                pos = fighter.pos - trail * back
                surface.blit(ghost, (round(pos.x) - ax, round(pos.y) - ay))
        surface.blit(image, (round(fighter.pos.x) - ax, round(fighter.pos.y) - ay))
        if fighter.aura_active:
            # A faint second pass over the body so the aura also tints the sprite.
            tint = tuple(round(c * 0.18) for c in self.fighter_def.aura)
            blit_glow(surface, radial_glow(18, tint), fighter.pos + self.chest)
        if fighter.statuses.active:
            vfx.draw_statuses(surface, fighter.pos, self.height, fighter.statuses.active, tick)
        if fighter.state == State.GUARD_BROKEN:
            # Dizzy stars circling over the head.
            for i in range(3):
                a = tick * 0.15 + i * 2 * math.pi / 3
                x = fighter.pos.x + math.cos(a) * 8
                y = fighter.pos.y - self.height - 4 + math.sin(a) * 3
                surface.fill((255, 230, 90), (round(x), round(y), 2, 2))


@dataclass
class Spark:
    pos: Vec2
    life: int
    max_life: int
    color: tuple[int, int, int]
    size: int
    rays: int = 0
    angle: float = 0.0


HELD_FX = ("gun", "vortex", "cables")
# A multi-hit move only draws a flurry of blows when the blows are what it is: a
# tornado or a vein is not a barrage of fists, whatever its hit count says.
FLURRY_FX = ("", "limb", "blade", "blade_hair", "rise", "clackers", "stomps")
# What a barrage throws, by its move's fx: fists unless said otherwise.
FLURRY_KINDS = {
    "blade": "blade",
    "blade_hair": "blade",
    "clackers": "clackers",
    "stomps": "stomps",
}
RUSH_HITS = 4  # this many blows or more in one move is a barrage (backdrop, camera)
HAMON_GOLD = (255, 214, 70)  # the Ripple's sunlight
# A single blow drawn as a swing (fists, feet, a Stand's punch): a thrown blade or a
# vein draws itself.
SMEAR_FX = ("",)


def hidden(fighter: Fighter) -> bool:
    """Not drawn at all: inside the opponent's body, travelling under the floor, or gone
    into a void of its own."""
    if fighter.inside is not None or fighter.vanished:
        return True
    attack = fighter.attack
    return (
        fighter.state == State.ATTACK
        and attack is not None
        and attack.move.burrow
        and attack.phase == 0
    )


class FightView:
    def __init__(
        self,
        stage: StageDef,
        fighter_defs: list[FighterDef],
        loadouts: list[Loadout | None] | None = None,
        size: tuple[int, int] = (480, 270),
    ) -> None:
        from jojo_arena.stages import stage_renderer

        self.renderer = stage_renderer(stage)
        loadouts = list(loadouts or [])
        loadouts += [None] * (len(fighter_defs) - len(loadouts))
        self.fighter_views = [
            FighterView(d, loadout) for d, loadout in zip(fighter_defs, loadouts, strict=False)
        ]

        self.fighter_defs = fighter_defs
        self.sparks: list[Spark] = []
        self._fx_voiced: dict[int, tuple[int, int]] = {}  # a move's own sound, once
        self._blown: dict[int, int] = {}  # attack serial whose explosion already went off
        self.shake = 0
        self.flash = 0  # white screen flash frames left
        self.waves: list[list] = []  # time stop shockwaves: [center, age]
        self.tick = 0
        self._overlays: dict[tuple, pygame.Surface] = {}
        self.words = sfx.SfxLayer()
        self.fx = vfx.EffectsLayer()
        self._seen: list[tuple] = [(None, -1), (None, -1)]  # (state, attack serial) per fighter
        self.duel: DuelScreen | None = None  # the rush duel close-up, while a clash lasts
        self.debug = False  # F3: draw the circles the simulation hits with
        self.cutscene = None  # the ultimate's cutscene being played, if any
        self.absent: set[int] = set()  # fighters thrown out of the fight by its finish
        self.pose_keys: tuple[str, str] = ("", "")  # shown over a prop that can be picked up
        # Impact frames: a couple of stark black and white frames on the biggest blows,
        # then a short punch-in of the camera on the point of impact.
        self.impact_f = 0
        self.punch_f = 0
        self.awaken_f = 0  # frames left of the awakening flourish
        self.awaken_at = 0  # which fighter is awakening
        self.impact_at = Vec2(240, 135)
        # The camera that frames the fight (zoom, punches, follows): see fight_camera.py.
        self.director = FightCamera(size)
        # The last positions of each curving shot (by id), for the trail drawn behind it.
        self._trails: dict[int, list[Vec2]] = {}
        self._seen_shots: set[int] = set()  # shots already greeted with a sound
        self._block_word_f = [0, 0]
        self._burst_word_f = 0

    # Reacting to the simulation ------------------------------------------------------

    def draw_spotlight(self, surface: pygame.Surface, fighter: Fighter, strength: float) -> None:
        """Dim the whole arena and draw this fighter again over it, its Stand with it: the
        winner's moment. `strength` goes from 0 (nothing) to 1."""
        if strength <= 0:
            return
        dark = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dark.fill((10, 8, 24, round(120 * min(1.0, strength))))
        surface.blit(dark, (0, 0))
        view = self.fighter_views[fighter.index]
        behind = self.stand_layer_y(fighter) <= fighter.pos.y
        if behind:
            view.draw_stand(surface, fighter, self.tick)
        view.draw(surface, fighter, self.tick)
        if not behind:
            view.draw_stand(surface, fighter, self.tick)

    def stand_layer_y(self, fighter: Fighter) -> float:
        """The depth a fighter's Stand is sorted at: where it is drawn (a pose can put
        it somewhere else than its usual spot)."""
        return self.fighter_views[fighter.index].stand_draw_spot(fighter).y

    def chest(self, index: int | None) -> Vec2:
        """Chest offset of one fighter, or the average of both when nobody in particular."""
        if index is not None:
            return self.fighter_views[index].chest
        a, b = (view.chest for view in self.fighter_views)
        return (a + b) * 0.5

    def on_events(self, events: list[Event], match: Match | None = None) -> None:
        sounds.play_events(events)
        if match is not None:
            self._comic(events, match)
            self.director.on_events(events, match, self.chest)
        for event in events:
            pos = event.pos + self.chest(event.fighter) if event.pos is not None else None
            if event.kind == "hit":
                heavy = event.value >= 80
                self.sparks.append(Spark(pos, 14, 14, (255, 210, 140), 16 if heavy else 10, 6))
                self.shake = max(self.shake, 8 if heavy else 3)
            elif event.kind in ("wall_bounce", "prop_break"):
                self.sparks.append(Spark(pos, 12, 12, (150, 130, 110), 12, 8))
                self.shake = max(self.shake, 6)
            elif event.kind == "prop_hit":
                self.sparks.append(Spark(pos, 8, 8, (170, 140, 100), 6, 4))
            elif event.kind in ("projectile_wall", "projectile_clash", "projectile_fade"):
                self.sparks.append(Spark(pos, 10, 10, (200, 200, 255), 8, 5))
            elif event.kind == "block":
                self.sparks.append(Spark(pos, 10, 10, (110, 170, 255), 9, 4))
            elif event.kind == "guard_break":
                self.sparks.append(Spark(pos, 20, 20, (255, 255, 255), 20, 10))
                self.shake = max(self.shake, 10)
            elif event.kind == "stylish":
                self.sparks.append(Spark(pos, 24, 24, (255, 200, 60), 18, 8))
            elif event.kind == "flash_cancel":
                self.sparks.append(Spark(pos, 12, 12, (255, 255, 255), 20, 12))
                self.flash = 6
            elif event.kind == "hha":
                aura = self.fighter_defs[event.fighter].aura
                self.sparks.append(Spark(pos, 30, 30, aura, 30, 12))
            elif event.kind == "clash_start":
                self.sparks.append(Spark(pos, 20, 20, (255, 255, 255), 24, 10))
                self.shake = max(self.shake, 8)
            elif event.kind in ("clash_win", "clash_tie"):
                self.sparks.append(Spark(pos, 24, 24, (255, 230, 150), 28, 12))
                self.shake = max(self.shake, 12)
            elif event.kind == "time_stop":
                self.waves.append([event.pos + self.chest(event.fighter), 0])
                self.shake = max(self.shake, 10)
            elif event.kind == "time_resume":
                self.flash = 8
            elif event.kind == "delayed_hits":
                self.sparks.append(Spark(pos, 26, 26, (255, 220, 160), 30, 12))
                self.shake = max(self.shake, 14)
            elif event.kind == "trap_triggered":
                aura = self.fighter_defs[event.fighter].aura
                self.sparks.append(Spark(event.pos + Vec2(0, -8), 12, 12, aura, 12, 6))
            elif event.kind == "trap_popped":
                # A lens going out without firing: a bubble, and nothing else.
                self.sparks.append(Spark(event.pos + Vec2(0, -6), 9, 9, (200, 240, 255), 10, 5))
            elif event.kind == "drain":
                self.sparks.append(Spark(pos, 16, 16, (230, 40, 60), 12, 6))
            elif event.kind == "hamon":
                # Burning a vampire: a bigger, hotter burst.
                color = (255, 150, 40) if event.value else (255, 226, 90)
                self.sparks.append(Spark(pos, 18, 18, color, 18 if event.value else 12, 8))
            elif event.kind == "ko":
                self.shake = max(self.shake, 14)
            elif event.kind == "explosion":
                self.sparks.append(Spark(event.pos, 30, 30, (255, 170, 60), 26, 12))
                self.shake = max(self.shake, 12)

    def impact(self, at: Vec2, frames: int = 2, punch: int = 5) -> None:
        """Stark impact frames, then a punch-in of the camera, on a big blow."""
        self.impact_f = max(self.impact_f, frames)
        self.punch_f = max(self.punch_f, frames + punch)
        self.impact_at = at

    def _shout_style(self, index: int):
        return sfx.shout_style(self.fighter_defs[index].aura)

    def _head(self, fighter: Fighter) -> Vec2:
        return fighter.pos + Vec2(0, -self.fighter_views[fighter.index].height - 8)

    def _status_event(self, kind: str, event: Event, match: Match, pos: Vec2) -> None:
        """A status catching, and the beat of one that is already working. The word is
        said once, when it takes; after that it is the body that shows it."""
        fx, words = self.fx, self.words
        if kind == "status_tick":
            active = match.fighters[event.fighter].statuses.active
            colors = {
                "burn": (120, 70, 40),
                "chill": (210, 236, 255),
                "shock": (240, 220, 120),
                "magnet": (176, 96, 236),
            }
            for name in active:
                fx.dust(event.pos + Vec2(0, -10), 3, 1.0, 1, colors.get(name, (150, 140, 160)), 20)
            return
        name = kind.removeprefix("status_")
        if name == "burn":
            fx.add(vfx.Flash(pos, 14, (255, 170, 60), 7))
            fx.dust(event.pos, 6, 1.4, 2, (160, 90, 40), 22)
            words.add(sfx.SIZZLE, pos + Vec2(0, -15), "impact", 2, 28, 0.4, 1)
        elif name == "chill":
            fx.add(vfx.Ring(pos, (190, 230, 255), 2.0, 12, 2))
            words.add(sfx.FREEZE, pos + Vec2(0, -15), sfx.ICE, 2, 26, 0.4, 1)
        elif name == "shock":
            fx.add(vfx.Flash(pos, 14, (255, 244, 170), 6))
            words.add(sfx.CRACKLE, pos + Vec2(0, -15), sfx.HAMON, 2, 26, 0.4, 1)
        elif name == "magnet":
            fx.add(vfx.Ring(pos, vfx.MAGNET, 2.0, 14, 2))
            words.add(sfx.CRACKLE, pos + Vec2(0, -15), "impact", 2, 26, 0.4, 1)

    def _comic(self, events: list[Event], match: Match) -> None:
        """Sound effects written on screen and impact effects, comic-book style."""
        words, fx = self.words, self.fx
        for event in events:
            kind = event.kind
            pos = event.pos + self.chest(event.fighter) if event.pos is not None else None
            if kind == "hit" and event.fighter is not None:
                attacker = match.fighters[1 - event.fighter]
                attack = attacker.attack
                move = attack.move if attack is not None else None
                if move is not None and move.hits > 1:
                    word = move.shout or "!"
                    base = attacker.stand_pos() or attacker.pos
                    center = base + self.chest(attacker.index) + Vec2(0, -24)
                    style = self._shout_style(attacker.index)
                    if attack.hits_done >= move.hits:
                        self.impact(pos)
                        words.add(word + " !", center + Vec2(0, -12), style, 3, 44, 0.3, 2)
                        words.add(sfx.DOGO, pos + Vec2(0, -16), "impact", 3, 36, 0.4, 1)
                        fx.add(vfx.Ring(pos, (255, 240, 200), 3.0, 12, 3))
                        fx.focus(pos, heavy=True)
                    elif attack.hits_done % 3 == 1:
                        # A shout every third blow, beside the thrower, away from the blows:
                        # the barrage itself stays in sight.
                        back = Vec2(-attack.aim.x, 0) * 26
                        short = len(word) <= 5  # ORA, MUDA: big; OVERDRIVE: smaller
                        scale = 3 if short and attack.hits_done % 2 else 2 if short else 1
                        words.scatter(
                            word, center + back, 12, style=style, scale=scale, life=24, rise=0.7
                        )
                    fx.add(vfx.Flash(pos, 12 if attack.hits_done % 2 else 7))
                    if attack.hamon:
                        fx.add(vfx.Ring(pos, HAMON_GOLD, 1.6, 9, 1))  # the Ripple running in
                    continue
                if event.value >= 70:
                    self.impact(pos)
                    words.add(sfx.DON if self.tick % 2 else sfx.DOGO, pos + Vec2(0, -14))
                    fx.add(vfx.Flash(pos, 18))
                    fx.add(vfx.Ring(pos, (255, 236, 190), 2.5, 10))
                    fx.focus(pos, heavy=True)
                elif event.value >= 35:
                    fx.add(vfx.Flash(pos, 11))
                    fx.focus(pos, heavy=False)
                else:
                    fx.add(vfx.Flash(pos, 7))
            elif kind == "block" and event.fighter is not None:
                if self._block_word_f[event.fighter] <= 0:
                    words.add(sfx.GA, pos + Vec2(0, -10), "block", 2, 18, 0.5)
                    self._block_word_f[event.fighter] = 12
                fx.add(vfx.Flash(pos, 8, (120, 170, 255)))
            elif kind == "guard_break":
                self.impact(pos)
                words.add(sfx.BAKI, pos + Vec2(0, -16), "white", 3, 40, 0.3, 2)
                fx.add(vfx.Ring(pos, (200, 220, 255), 3.0, 14, 3))
                fx.focus(pos, heavy=True)
            elif kind == "wall_bounce":
                words.add(sfx.DON, pos + Vec2(0, -12), "impact", 2, 30)
                fx.dust(event.pos, 8, 1.6)
                fx.add(vfx.Ring(pos, (220, 200, 170), 2.0, 10))
            elif kind == "prop_break":
                words.add(sfx.BAKI, pos + Vec2(0, -8), "impact", 2, 30)
                fx.dust(event.pos, 10, 1.8, 4)
            elif kind == "ko" and event.fighter is not None:
                loser = match.fighters[event.fighter]
                sound_pack.say(sound_pack.generic_slot(self.fighter_defs[loser.index].id, "ko"))
                self.impact(pos, frames=3, punch=10)
                words.add(sfx.BAAN, self._head(loser) + Vec2(0, -6), "ko", 4, 80, 0.15, 1)
                fx.add(vfx.Ring(pos, (255, 90, 90), 3.5, 18, 3))
                fx.dust(loser.pos, 12, 2.0, 4)
            elif kind == "cutscene_start" and match.cutscene is not None:
                self.cutscene = make_cutscene(self, match, match.cutscene)
            elif kind == "cutscene_end":
                self.cutscene = None
                self.flash = 6
                self.shake = max(self.shake, 12)
                victim = match.fighters[1 - event.fighter] if event.fighter is not None else None
                if victim is not None:
                    self.impact(victim.pos + self.chest(victim.index), frames=3, punch=8)
            elif kind == "clash_start":
                shouts = tuple(self._rush_word(f) for f in match.fighters)
                self.duel = DuelScreen(self.fighter_views, self.fighter_defs, shouts)
                self.flash = 6
            elif kind == "clash_tie":
                self.duel = None
                self.flash = 8
            elif kind == "clash_win" and event.fighter is not None:
                self.duel = None
                self.flash = 8
                champion = match.fighters[event.fighter]
                self.impact(pos, frames=3)
                shout = self._rush_word(champion) + " !"
                words.add(shout, self._head(champion), self._shout_style(champion.index), 3, 50)
                words.add(sfx.DOGO, pos, "impact", 3, 40, 0.4, 2)
                fx.add(vfx.Ring(pos, (255, 240, 200), 4.0, 16, 3))
                fx.focus(pos, heavy=True)
            elif kind == "awaken" and event.fighter is not None:
                user = match.fighters[event.fighter]
                aura = self.fighter_defs[user.index].aura
                self.awaken_f = AWAKEN_F
                self.awaken_at = event.fighter
                self.flash = 10
                self.shake = max(self.shake, 10)
                for radius in (3.0, 5.0):
                    fx.add(vfx.Ring(pos, aura, radius, 24, 3))
                fx.focus(pos, heavy=True)
                label = user.kit.awakening.label if user.kit.awakening else ""
                if label:
                    words.add(label, self._head(user), self._shout_style(user.index), 2, 70)
                words.add(sfx.DODODO, self._head(user) + Vec2(0, -10), "menace", 2, 60, 0.25, 1)
            elif kind in ("hha", "gha") and event.fighter is not None:
                user = match.fighters[event.fighter]
                aura = self.fighter_defs[user.index].aura
                fx.add(vfx.Ring(pos, aura, 4.0, 18, 3))
                words.add(sfx.DODODO, self._head(user) + Vec2(0, -8), "menace", 2, 50, 0.25, 1)
            elif kind == "stance_switch" and event.fighter is not None:
                user = match.fighters[event.fighter]
                if user.switch_target != user.base_stance:
                    fx.add(vfx.Ring(pos, self.fighter_defs[user.index].aura, 2.5, 14, 2))
                    side = -1 if user.facing.x >= 0 else 1
                    words.menace(user.pos + self.chest(user.index), side)
            elif kind == "delayed_hits":
                self.impact(pos, frames=3)
                words.add(sfx.DOGO, pos + Vec2(0, -10), "impact", 3, 44, 0.3, 2)
                fx.add(vfx.Ring(pos, (255, 230, 180), 3.5, 16, 3))
                fx.focus(pos, heavy=True)
            elif kind == "stylish":
                fx.add(vfx.Ring(pos, (255, 210, 90), 2.5, 14))
            elif kind == "throw" and event.fighter is not None:
                thrower = match.fighters[event.fighter]
                self.fighter_views[event.fighter].throw_f = 14
                aim = (match.opponent(thrower).pos - thrower.pos).normalized()
                fx.add(vfx.SpeedLines(pos, aim))
                if event.value >= match.rules.strong_throw:
                    # A Stand of brute force: the prop leaves like a cannonball.
                    fx.add(vfx.SpeedLines(pos + Vec2(0, -6), aim))
                    fx.add(vfx.Ring(pos, (255, 240, 200), 2.5, 10))
                    words.add(sfx.DON, self._head(thrower), "impact", 2, 26, 0.4, 1)
                    self.shake = max(self.shake, 6)
            elif kind in ("pickup", "drop"):
                fx.dust(event.pos, 4, 0.8, 2)
            elif kind == "prop_respawn":
                fx.add(vfx.Ring(event.pos + Vec2(0, -4), (255, 236, 180), 1.5, 14, 1))
                fx.add(vfx.Flash(event.pos + Vec2(0, -4), 10, (255, 236, 180), 10))
            elif kind == "remote_start" and event.fighter is not None:
                aura = self.fighter_defs[event.fighter].aura
                fx.add(vfx.Ring(event.pos + Vec2(0, -14), aura, 2.5, 16, 2))
                words.add(sfx.MENACE * 3, event.pos + Vec2(0, -34), "menace", 2, 40, 0.3, 1)
            elif kind == "possessed" and event.fighter is not None:
                victim = match.fighters[event.fighter]
                aura = self.fighter_defs[1 - event.fighter].aura
                fx.add(vfx.Ring(pos, aura, 3.0, 18, 3))
                words.add(sfx.MENACE * 4, self._head(victim), "menace", 2, 60, 0.25, 1)
            elif kind == "arena_exit":
                # Through the wall: the fight goes on in the arena behind it.
                self.follow_arena(match)
                self.impact(event.pos, frames=2, punch=6)
                self.shake = max(self.shake, 16)
                self.flash = max(self.flash, 8)
                fx.dust(event.pos, 18, 2.8, 5, (150, 150, 168), 30)
                words.add(sfx.BAAN, event.pos + Vec2(0, 30), "ko", 3, 50, 0.2, 2)
            elif kind == "hazard_warn":
                # Something overhead starts to give.
                words.add(sfx.MENACE * 3, event.pos + Vec2(0, -30), "menace", 2, 40, 0.3, 1)
            elif kind == "hazard_drop":
                self.impact(event.pos, frames=1, punch=4)
                self.shake = max(self.shake, 12)
                fx.dust(event.pos, 14, 2.4, 4, (120, 110, 104), 26)
                fx.add(vfx.Ring(event.pos, (255, 220, 160), (event.value or 20) / 6, 16, 2))
                words.add(sfx.DOGO, event.pos + Vec2(0, -22), "impact", 3, 40, 0.3, 2)
            elif kind == "crumble":
                # Beaten down: it groans, cracks run up it, and it starts to lean.
                self.shake = max(self.shake, 10)
                fx.dust(event.pos, 10, 1.6, 4, (150, 140, 124), 30)
                words.add(sfx.MENACE * 4, event.pos + Vec2(0, -40), "menace", 3, 70, 0.25, 2)
            elif kind == "collapse":
                self.impact(event.pos, frames=2, punch=6)
                self.shake = max(self.shake, 18)
                self.flash = max(self.flash, 6)
                fx.dust(event.pos, 26, 3.0, 6, (160, 148, 130), 40)
                fx.add(vfx.Ring(event.pos, (230, 214, 180), (event.value or 30) / 5, 20, 3))
                words.add(sfx.BOOM, event.pos + Vec2(0, -30), "impact", 3, 60, 0.25, 2)
            elif kind == "dust":
                fx.dust(event.pos, 10, 1.8, 3, (206, 178, 120), 22)
            elif kind == "stand_struck":
                # What the Stand away is weak to reached it: Geb's water boils away.
                fx.dust(event.pos, 14, 2.2, 4, (226, 232, 240), 30)
                words.add(sfx.SIZZLE, event.pos + Vec2(0, -20), "impact", 2, 40, 0.3, 1)
            elif kind == "rain":
                # The water Geb threw up comes back down.
                fx.dust(event.pos + Vec2(0, -16), 14, 2.0, 3, (150, 190, 222), 26)
            elif kind == "lurker_warn":
                # Heard: the floor where they stood starts to churn.
                words.add(sfx.MENACE * 3, pos + Vec2(0, -26), "menace", 2, 34, 0.3, 1)
            elif kind == "lurker_strike":
                self.shake = max(self.shake, 8)
                fx.dust(event.pos, 12, 2.2, 3, (120, 160, 196), 24)
                fx.add(vfx.Ring(event.pos, (176, 206, 230), (event.value or 15) / 6, 14, 2))
                words.add(sfx.BAKI, event.pos + Vec2(0, -22), "impact", 2, 34, 0.35, 1)
            elif kind == "hazard_spikes":
                self.shake = max(self.shake, 8)
                fx.focus(pos, heavy=True)
                words.add(sfx.BAKI, pos + Vec2(0, -16), "impact", 2, 30, 0.4, 1)
            elif kind in ("infiltrate", "infiltrate_end") and event.fighter is not None:
                # A body going into another one, or tearing back out of it.
                flesh = self.fighter_defs[event.fighter].color
                fx.dust(event.pos, 8, 1.6, 3, shade(flesh, -20), 20)
                fx.add(vfx.Ring(pos, shade(flesh, 40), 2.2, 14, 2))
                if kind == "infiltrate_end":
                    words.add(sfx.BAKI, pos + Vec2(0, -14), "impact", 2, 30, 0.4, 1)
            elif kind == "counter" and event.fighter is not None:
                user = match.fighters[event.fighter]
                self.impact(pos)
                aura = self.fighter_defs[user.index].aura
                words.add(sfx.DON, self._head(user), "white", 3, 40, 0.3, 2)
                fx.add(vfx.Ring(pos, aura, 3.5, 16, 3))
                fx.focus(pos, heavy=True)
                self.flash = max(self.flash, 4)
            elif kind == "hamon":
                burns = bool(event.value)
                fx.add(vfx.Ring(pos, (255, 220, 80), 3.5 if burns else 2.5, 14, 2))
                fx.add(vfx.Flash(pos, 20 if burns else 14, (255, 210, 60), 8))
                pounding = event.fighter is not None and any(
                    self._rush_contact(f) is not None for f in match.fighters
                )
                if not pounding or self.tick % 4 == 0:
                    # Under a barrage the crackle would cover the blows: now and then only.
                    words.add(sfx.CRACKLE, pos + Vec2(0, -12), sfx.HAMON, 2, 26, 0.5, 1)
            elif kind == "cage":
                self.impact(pos)
                words.add(sfx.RATTLE, pos + Vec2(0, -24), "impact", 3, 40, 0.3, 2)
                fx.add(vfx.Ring(event.pos, (180, 180, 196), 3.0, 18, 2))
                self.shake = max(self.shake, 8)
            elif kind == "catch" and event.fighter is not None:
                fx.add(vfx.Flash(pos, 8, (240, 240, 255), 4))
            elif kind == "cage_end":
                words.add(sfx.RATTLE, event.pos + Vec2(0, -10), "impact", 2, 30, 0.3, 1)
                fx.dust(event.pos, 8, 1.6, 2, (170, 170, 184), 18)
            elif kind == "dawn":
                words.add(text.DAWN, Vec2(240, 96), sfx.HAMON, 3, 110, 0.05, 0)
                self.flash = max(self.flash, 10)
            elif kind == "freeze" and event.fighter is not None:
                fx.add(vfx.Ring(pos, (190, 230, 255), 2.5, 14, 2))
                fx.add(vfx.Flash(pos, 16, (200, 236, 255), 8))
                fx.dust(event.pos, 6, 1.2, 2, (220, 240, 255), 18)
                words.add(sfx.FREEZE, pos + Vec2(0, -14), sfx.ICE, 2, 30, 0.4, 1)
            elif kind.startswith("status_") and event.fighter is not None:
                self._status_event(kind, event, match, pos)
            elif kind == "sunburn" and event.fighter is not None:
                fx.dust(event.pos + Vec2(0, -10), 3, 0.8, 1, (120, 110, 110), 22)
                if event.value:
                    words.add(sfx.SIZZLE, pos + Vec2(0, -16), "impact", 2, 24, 0.5, 1)
            elif kind == "explosion":
                blast = event.pos + Vec2(0, -6)
                self.impact(blast, frames=1, punch=4)
                fx.explosion(blast, event.value, ground=event.pos)
                fx.dust(event.pos, 10, 2.2, 4, (90, 80, 76), 26)
                words.add(sfx.BOOM, blast + Vec2(0, -14), "impact", 3, 40, 0.4, 2)
            elif kind == "reflect" and event.fighter is not None:
                aura = self.fighter_defs[event.fighter].aura
                fx.add(vfx.Ring(pos, aura, 2.0, 12, 2))
                fx.add(vfx.Flash(pos, 14, (255, 236, 150), 6))
                words.add(sfx.CRACKLE, pos + Vec2(0, -12), sfx.HAMON, 2, 24, 0.5, 1)
            elif kind == "burst":
                fx.add(vfx.Ring(pos, (200, 240, 255), 1.2, 10, 1))
                fx.add(vfx.Flash(pos, 10, (255, 236, 150), 6))
                if self._burst_word_f <= 0:
                    words.add(sfx.POP, pos + Vec2(0, -10), sfx.HAMON, 2, 24, 0.5, 1)
                    self._burst_word_f = 8
            elif kind == "foreseen" and event.fighter is not None:
                seer = match.fighters[1 - event.fighter]
                words.add(text.FORESEEN, self._head(seer), self._shout_style(seer.index), 2, 60)
            elif kind == "armor":
                fx.add(vfx.Flash(pos, 16, (255, 150, 60), 6))
                fx.add(vfx.Ring(pos, (255, 170, 80), 2.0, 10))
            elif kind == "revealed" and event.pos is not None:
                # Found, wherever it hid: a ring round it.
                fx.add(vfx.Ring(event.pos + Vec2(0, -14), (255, 230, 150), 2.4, 18, 2))
            elif kind == "roamer_windup":
                words.add(text.LALIHO, event.pos + Vec2(0, -60), "impact", 2, 40, 0.2, 2)
            elif kind == "roamer_hit" and event.pos is not None:
                fx.add(vfx.Flash(event.pos, 12, (255, 255, 255), 5))
            elif kind == "roamer_banished" and event.pos is not None:
                fx.add(vfx.Ring(event.pos + Vec2(0, -20), (200, 120, 230), 3.0, 22, 2))
                fx.dust(event.pos, 8, 1.4, 2, (150, 90, 170), 24)
            elif kind == "learned" and event.fighter is not None:
                # A blow it has taken before: it is met, steel on steel.
                knower = match.fighters[event.fighter]
                fx.add(vfx.Flash(event.pos + Vec2(0, -14), 18, (255, 255, 255), 6))
                words.add(
                    text.LEARNED_WORD, self._head(knower), self._shout_style(knower.index), 2, 50
                )
            elif kind == "learn" and event.fighter is not None:
                # A new blow remembered: it grows.
                learner = match.fighters[event.fighter]
                aura = self.fighter_defs[learner.index].aura
                fx.add(vfx.Ring(learner.pos + Vec2(0, -14), aura, 1.6, 14, 1))
                words.add(text.LEARN_WORD, self._head(learner), "white", 1, 30)

    def _rush_word(self, fighter: Fighter) -> str:
        """What a fighter shouts while mashing a rush: its rush move's shout."""
        for move in fighter.kit.all_moves():
            if move.hits > 1 and move.shout:
                return move.shout
        return "!"

    def _observe(self, match: Match) -> None:
        """Effects that follow what fighters are doing rather than one event."""
        for fighter in match.fighters:
            i = fighter.index
            last_state, last_serial = self._seen[i]
            attack = fighter.attack
            serial = attack.serial if attack is not None else last_serial
            if fighter.state == State.POSE and last_state != State.POSE:
                sound_pack.say(sound_pack.generic_slot(self.fighter_defs[i].id, "pose"))
            if fighter.state == State.DASH and last_state != State.DASH:
                audio.play("whoosh", 0.5)
                self.fx.dust(fighter.pos, 5, 1.0)
                self.fx.add(vfx.SpeedLines(fighter.pos + self.chest(i), fighter.dash_dir))
            if attack is not None and serial != last_serial and fighter.state == State.ATTACK:
                move = attack.move
                audio.play("beam" if move.fx == "beam" else "whoosh", 0.7 if move.fx else 0.35)
                # The player's sound pack may have this fighter's voice for this move.
                fighter_id = self.fighter_defs[i].id
                sound_pack.say(sound_pack.move_slot(fighter_id, fighter.kit, fighter.stance, move))
                if move.shout and move.hits <= 1:
                    self.words.add(move.shout, self._head(fighter), self._shout_style(i), 2, 46)
                elif move.hits > 1:
                    self.words.add(sfx.DODODO, self._head(fighter), "menace", 2, 30, 0.4, 1)
            if (
                attack is not None
                and attack.move.fx == "explosion"
                and attack.active
                and self._blown.get(i) != attack.serial
            ):
                # The fighter is the bomb: it goes off around them, as wide as the move.
                self._blown[i] = attack.serial
                radius = max(20.0, attack.move.radius)
                center = fighter.pos + self.chest(i)
                self.fx.explosion(center, radius, ground=fighter.pos, pieces=14)
                self.impact(center, frames=2, punch=6)
                self.shake = max(self.shake, 16)
                self.words.add(sfx.BOOM, center + Vec2(0, -22), "impact", 3, 44, 0.3, 2)
            if fighter.state == State.BREATHE and fighter.state_f % 14 == 0:
                # Ripples of Hamon spreading from the breathing fighter.
                self.fx.add(vfx.Ring(fighter.pos + self.chest(i), (255, 214, 80), 1.8, 18, 1))
                if fighter.state_f % 56 == 0:
                    words = sfx.BREATH
                    self.words.add(words, self._head(fighter), sfx.HAMON, 2, 46, 0.3, 0)
            ready = fighter.kit.pose_counter_ready_f
            if (
                fighter.state == State.POSE
                and fighter.kit.pose_counter
                and fighter.state_f == ready
            ):
                # "Your next line is...!": he calls the opponent's next move.
                opponent = match.opponent(fighter)
                move = opponent.kit.move(opponent.stance, opponent.last_slot)
                line = (move.shout or move.label) if move is not None else "!"
                head = self._head(fighter)
                style = self._shout_style(i)
                self.words.add(text.NEXT_LINE, head + Vec2(0, -10), style, 1, 70, 0.1, 0)
                self.words.add(line.rstrip(" !") + " !", head, style, 2, 70, 0.1, 0)
            if fighter.state == State.POSE and fighter.state_f % 16 == 0:
                side = 1 if (fighter.state_f // 16) % 2 else -1
                self.words.menace(fighter.pos + self.chest(i), side)
            if match.clash is not None and i == 0:
                self.shake = max(self.shake, 3)
                if self.tick % 4 == 0:
                    self.fx.focus(match.clash.pos + self.chest(None), heavy=True)
            if match.clash is not None and self.tick % 6 == i * 3:
                away = (fighter.pos - match.clash.pos).normalized()
                center = fighter.pos + self.chest(i) + away * 30 + Vec2(0, -6)
                style = self._shout_style(i)
                self.words.scatter(self._rush_word(fighter), center, 16, style=style, life=18)
            self._seen[i] = (fighter.state, serial)
            self._block_word_f[i] = max(0, self._block_word_f[i] - 1)

    def follow_arena(self, match: Match) -> None:
        """Draw the arena the fight is really in: another one after an exit, the first
        one again when a new round starts in it."""
        name = match.arena.name
        if name and name != self.renderer.stage.id:
            from jojo_arena.stages import load_stage, stage_renderer

            self.renderer = stage_renderer(load_stage(name))

    def update(self, match: Match | None = None) -> None:
        if match is not None:
            self.follow_arena(match)
        for view in self.fighter_views:
            view.throw_f = max(0, view.throw_f - 1)
        self.impact_f = max(0, self.impact_f - 1)
        self.punch_f = max(0, self.punch_f - 1)
        self.awaken_f = max(0, self.awaken_f - 1)
        self._burst_word_f = max(0, self._burst_word_f - 1)
        for view in self.fighter_views:
            view.celebrate_f = view.celebrate_f + 1 if view.celebrating else 0
        if match is not None:
            for view, fighter in zip(self.fighter_views, match.fighters, strict=True):
                view.use_stance(fighter)
            self._observe(match)
            if match.clash is None:
                self.duel = None
            elif self.duel is not None:
                self.duel.update(self.tick)
            if match.cutscene is None:
                self.cutscene = None
            elif self.cutscene is not None:
                self.cutscene.update(match.cutscene.frame)
            self._follow_trails(match)
            for view, fighter in zip(self.fighter_views, match.fighters, strict=True):
                view.pounded = self._rush_contact(match.opponent(fighter)) is not None
            if match.cutscene is not None or match.clash is not None:
                self.director.reset()  # those screens have their own framing
            else:
                for fighter in match.fighters:
                    contact = self._rush_contact(fighter)
                    if contact is not None:
                        self.director.camera.focus(contact, 1.6, 4, priority=2)
                        self.shake = max(self.shake, 2)
                self.director.update(match, self.chest, hidden)
        self.words.update()
        self.fx.update()
        for wave in self.waves:
            wave[1] += 1
        self.waves = [w for w in self.waves if w[1] < 40]
        self.tick += 1
        for spark in self.sparks:
            spark.life -= 1
            spark.angle += 0.15
        self.sparks = [s for s in self.sparks if s.life > 0]
        if self.shake:
            self.shake -= 1
        if self.flash:
            self.flash -= 1

    # Drawing ---------------------------------------------------------------------------

    def draw(self, surface: pygame.Surface, match: Match) -> None:
        if match.cutscene is not None and self.cutscene is not None:
            self.cutscene.draw(surface)
            self._finish_frame(surface)
            return
        if match.clash is not None and self.duel is not None:
            # The rush duel leaves the arena for its own close-up screen.
            self.duel.draw(surface, match, self.tick)
            self._draw_duel_bar(surface, match)
            self._finish_frame(surface)
            return
        self.renderer.draw_background(surface)
        self.renderer.draw_floor_details(surface, match.arena)
        draw_sun = getattr(self.renderer, "draw_sun", None)
        if draw_sun is not None and match.arena.sun_windows:
            draw_sun(surface, match.arena, sun_amount(match), match.arena.sun_spread(match.tick))
        for fighter in match.fighters:
            if hidden(fighter) or fighter.index in self.absent:
                continue
            shadow = self.fighter_views[fighter.index].shadow
            blit_shadow(surface, (fighter.pos.x, fighter.pos.y), *shadow)
        for projectile in match.projectiles:
            blit_shadow(surface, (projectile.pos.x, projectile.pos.y), 8, 3)
        for trap in match.traps:
            self._draw_trap(surface, trap)
        if match.arena.cage is not None:
            self._draw_cage(surface, match)
        for web in match.webs:
            aura = self.fighter_defs[web.owner].aura
            for a, b in web.edges:
                vfx.draw_thread(surface, web.nodes[a], web.nodes[b], aura, self.tick)
        self._draw_hazards_under(surface, match)
        for fighter in match.fighters:
            self._draw_falling_strike(surface, fighter)
        for fighter in match.fighters:
            contact = self._rush_contact(fighter)
            if contact is not None:
                color = self._rush_color(fighter)
                vfx.draw_rush_backdrop(surface, contact, color, self.tick)
        drawables = [(o.rect.bottom, 0, o) for o in match.arena.obstacles if o.solid]
        drawables += [
            (f.pos.y, 1, f) for f in match.fighters if not hidden(f) and f.index not in self.absent
        ]
        for fighter in match.fighters:
            view = self.fighter_views[fighter.index]
            present = not hidden(fighter) and fighter.index not in self.absent
            if view.stand_presence(fighter) > 0 and present:
                drawables.append((self.stand_layer_y(fighter), 2, fighter))
        for _, kind, item in sorted(drawables, key=lambda d: (d[0], d[1])):
            if kind == 0:
                self.renderer.draw_obstacle(surface, item)
            elif kind == 1:
                self.fighter_views[item.index].draw(surface, item, self.tick)
            else:
                self.fighter_views[item.index].draw_stand(surface, item, self.tick)
        for roamer in match.arena.hazards.roamers:
            if roamer.present:
                vfx.draw_roamer(surface, roamer)
        for lurker in match.arena.hazards.lurkers:
            if lurker.lash and lurker.struck_at is not None:
                # Out of its pool to where it heard them, then back under the water.
                fade = lurker.lash / 14
                vfx.draw_water_lash(surface, lurker.defn.spot, lurker.struck_at, fade, self.tick)
        for drop in match.arena.hazards.drops:
            if drop.spot is not None:
                vfx.draw_falling(surface, drop.defn.look, drop.spot, drop.warning)
        for fighter in match.fighters:
            self._draw_hidden(surface, fighter, match)
            self._voice_of_move(fighter)
            self._draw_reach(surface, fighter)
            self._draw_rush(surface, fighter)
            self._draw_smear(surface, fighter)
            self._draw_reticle(surface, fighter)
            self._draw_remote(surface, fighter)
        for projectile in match.projectiles:
            trail = self._trails.get(id(projectile))
            if trail:
                vfx.draw_trail(surface, trail, self._trail_color(projectile))
            self._draw_projectile(surface, projectile, match)
        self._draw_carried_props(surface, match)
        for fighter in match.fighters:
            charge = fighter.awakening_charge
            if charge > 0:
                view = self.fighter_views[fighter.index]
                if fighter.kit.awakening.flourish == "mask":
                    # Putting the mask on: it closes over his face while he stands there.
                    head = fighter.pos + Vec2(0, -view.height + 2)
                    vfx.draw_stone_mask(surface, head, 0.4 + 0.6 * charge)
                else:
                    # Power welling up: the aura swells round the body as the gauge fills.
                    aura = self.fighter_defs[fighter.index].aura
                    radius = round(10 + 18 * charge)
                    blit_glow(surface, radial_glow(radius, aura), fighter.pos + view.chest)
                if (self.tick // 6) % 2 == 0:
                    self.words.menace(fighter.pos + self.chest(fighter.index), 1)

        if self.awaken_f and self.awaken_at < len(match.fighters):
            user = match.fighters[self.awaken_at]
            grow = min(1.0, (AWAKEN_F - self.awaken_f) / 18)
            if user.kit.awakening is not None and user.kit.awakening.flourish == "mask":
                # The mask and the Red Stone, growing over the one who put them on.
                head = user.pos + Vec2(0, -self.fighter_views[user.index].height - 10)
                vfx.draw_stone_mask(surface, head, grow)
            else:
                # The power let loose: rings of the aura sweeping out from the body.
                aura = self.fighter_defs[user.index].aura
                center = user.pos + self.chest(user.index)
                for k in range(3):
                    radius = round(8 + (AWAKEN_F - self.awaken_f) * (1.6 + k * 0.7))
                    if radius < 140:
                        pygame.draw.circle(surface, aura, center.as_ints(), radius, 2)
        self.renderer.draw_lights(surface, self.tick)
        for i, dust in enumerate(match.dusts):
            if dust.defn.look == "rain":
                fade = dust.life / max(1, dust.defn.lifetime_f)
                seed = i * 17 + dust.owner
                vfx.draw_rain(surface, dust.pos, dust.defn.radius, fade, self.tick, seed)
        draw_weather = getattr(self.renderer, "draw_weather", None)
        if draw_weather is not None:
            draw_weather(surface, match, match.tick)
        for fighter in match.fighters:
            if fighter.state in (State.GUARD, State.BLOCKSTUN):
                shield = fighter.pos + fighter.facing * 10 + self.chest(fighter.index)
                blit_glow(surface, radial_glow(10, (30, 50, 90)), shield)
        if match.super_user is not None:
            # Heart Heat flash: the world goes dark, only the user stays lit.
            surface.blit(self._overlay(surface.get_size(), (8, 4, 20, 150)), (0, 0))
            user = match.fighters[match.super_user]
            aura = self.fighter_defs[user.index].aura
            glow = radial_glow(40, tuple(c // 2 for c in aura))
            blit_glow(surface, glow, user.pos + self.chest(user.index))
            if not hidden(user):
                self.fighter_views[user.index].draw(surface, user, self.tick)
        for spark in self.sparks:
            self._draw_spark(surface, spark)
        for center, age in self.waves:
            # The time stop shockwave: a ring sweeping out over the arena.
            radius = 8 + age * 9
            ring = (255, 255, 255) if age % 4 < 2 else (180, 160, 255)
            pygame.draw.circle(surface, ring, center.as_ints(), radius, 2)
        self.fx.draw(surface)
        if self.debug:
            self._draw_debug(surface, match)
        if match.clash is not None:
            self._draw_clash(surface, match)
        if match.time_stop is not None and match.super_freeze == 0:
            # Stopped time: the whole picture turns to its negative.
            negative = surface.copy()
            surface.fill((255, 255, 255))
            surface.blit(negative, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
        if match.slowmo:
            surface.blit(self._overlay(surface.get_size(), (40, 30, 90, 50)), (0, 0))
        if self.impact_f:
            self._draw_impact_frame(surface, match)
        self.words.draw(surface)
        self._finish_frame(surface)

    def _draw_impact_frame(self, surface: pygame.Surface, match: Match) -> None:
        """An anime impact frame: the fighters as flat silhouettes, black on white or white
        on black, with speed lines bursting from the blow."""
        light = self.impact_f % 2 == 0
        paper, ink = ((240, 236, 228), (16, 10, 20)) if light else ((16, 10, 20), (250, 246, 240))
        surface.fill(paper)
        center = self.impact_at
        rng = random.Random(self.tick)
        for _ in range(40):
            angle = rng.uniform(0, math.tau)
            inner = rng.uniform(18, 40)
            a = center + Vec2.from_angle(angle, inner)
            b = center + Vec2.from_angle(angle, inner + rng.uniform(120, 320))
            pygame.draw.line(surface, ink, a.as_ints(), b.as_ints(), rng.choice((1, 2, 3)))
        for fighter in match.fighters:
            view = self.fighter_views[fighter.index]
            image = view.current_frame(fighter)
            mask = pygame.mask.from_surface(image)
            silhouette = mask.to_surface(setcolor=(*ink, 255), unsetcolor=(0, 0, 0, 0))
            ax, ay = view.sprites.anchor
            _, flip = sprite_direction(fighter.facing.x, fighter.facing.y)
            if flip:
                ax = image.get_width() - 1 - ax
            surface.blit(silhouette, (round(fighter.pos.x) - ax, round(fighter.pos.y) - ay))
        blit_glow(surface, radial_glow(18, (255, 255, 255) if not light else (90, 80, 70)), center)

    def _finish_frame(self, surface: pygame.Surface) -> None:
        """Screen-wide touches applied last: camera punch-in, white flash and shake. The
        punch-in is the old fixed one, for when the moving camera is off."""
        if self.punch_f and not self.impact_f and not self.director.enabled:
            width, height = surface.get_width() // 2, surface.get_height() // 2
            x = round(min(max(self.impact_at.x - width / 2, 0), surface.get_width() - width))
            y = round(min(max(self.impact_at.y - height / 2, 0), surface.get_height() - height))
            zoomed = pygame.transform.scale(
                surface.subsurface((x, y, width, height)),
                (
                    surface.get_width(),
                    surface.get_height(),
                ),
            )
            surface.blit(zoomed, (0, 0))
        if self.flash:
            surface.blit(
                self._overlay(surface.get_size(), (255, 255, 255, 20 * self.flash)), (0, 0)
            )
        if self.shake:
            # Big hits shake harder; the shake settles as it runs out.
            amplitude = 1 + min(2, self.shake // 5)
            dx = amplitude if self.shake % 2 else -amplitude
            dy = (amplitude - 1 or 1) * (1 if self.shake % 4 < 2 else -1)
            surface.scroll(dx, dy)

    def _overlay(self, size: tuple[int, int], rgba: tuple[int, int, int, int]) -> pygame.Surface:
        """Full-screen translucent color, cached per size and color."""
        key = (size, rgba)
        if key not in self._overlays:
            overlay = pygame.Surface(size, pygame.SRCALPHA)
            overlay.fill(rgba)
            self._overlays[key] = overlay
        return self._overlays[key]

    def _draw_trap(self, surface: pygame.Surface, trap) -> None:
        """Threads laid on the ground: faint lines in the owner's color, a slight shimmer.
        A trap that erupts in fire is an ankh drawn into the floor instead."""
        aura = self.fighter_defs[trap.owner].aura
        if trap.defn.projectile.look == "eruption":
            vfx.draw_floor_ankh(surface, trap.pos, self.tick, aura)
            return
        if trap.defn.projectile.look == "tar":
            vfx.draw_tar_puddle(surface, trap.pos, trap.defn.radius, self.tick)
            return
        if trap.defn.projectile.look == "reflection":
            vfx.draw_water_puddle(surface, trap.pos, trap.defn.radius, self.tick)
            return
        if trap.defn.projectile.look == "outlet":
            vfx.draw_outlet(surface, trap.pos, self.tick)
            return
        if trap.defn.projectile.look == "live_wire":
            vfx.draw_power_line(surface, trap.pos, trap.defn.pull_range, self.tick)
            return
        dim = tuple(c // 3 for c in aura)
        r = trap.defn.radius
        center = trap.pos
        for i in range(3):
            a = i * math.pi / 3 + 0.3
            start = center + Vec2.from_angle(a, r)
            end = center - Vec2.from_angle(a, r)
            pygame.draw.line(surface, dim, start.as_ints(), end.as_ints())
        if (self.tick // 20) % 3 == 0:
            surface.set_at(center.as_ints(), aura)

    def _draw_falling_strike(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """A heavy object dropping on a spot (moves that land on the target): its shadow
        grows on the floor while it falls."""
        attack = fighter.attack
        if attack is None or not attack.move.at_target or attack.phase > 1:
            return
        if attack.move.fx in ("tentacle", "hair", "vine"):
            self._draw_ground_tentacles(surface, fighter)
            return
        if attack.move.fx == "beam":
            self._draw_falling_beam(surface, fighter)
            return
        if attack.move.fx == "lenses":
            self._draw_closing_lenses(surface, fighter)
            return
        if attack.move.fx == "bubbles":
            self._draw_bubble_dome(surface, fighter)
            return
        if attack.move.fx == "ankhs":
            self._draw_closing_ankhs(surface, fighter)
            return
        if attack.move.fx == "rise":
            self._draw_floor_opening(surface, fighter)
            return
        if attack.move.fx == "ice_spikes":
            up = 1.0 if attack.phase else (attack.frame + 1) / max(1, attack.move.startup_f)
            vfx.draw_ice_spikes(
                surface, attack.target, attack.move.radius, up if attack.phase else up * 0.3
            )
            return
        if attack.move.fx == "icicle":
            if attack.phase == 0:
                t = (attack.frame + 1) / max(1, attack.move.startup_f)
                blit_shadow(surface, (attack.target.x, attack.target.y), round(12 * t) + 4, 4)
                vfx.draw_icicle(surface, attack.target - Vec2(0, (1 - t * t) * 120 + 4), 1.0)
            return
        if attack.phase != 0:
            return
        progress = attack.frame / max(1, attack.move.startup_f)
        target = attack.target
        size = round(attack.move.radius * 2 * (0.3 + 0.7 * progress))
        blit_shadow(surface, (target.x, target.y), size, max(3, size // 3))
        height = 120 * (1 - progress)
        block = pygame.Rect(0, 0, 30, 18)
        block.midbottom = (round(target.x), round(target.y - height))
        surface.fill(OUTLINE, block.inflate(2, 2))
        surface.fill((90, 96, 108), block)
        surface.fill((140, 146, 160), (block.x, block.y, block.w, 4))

    def _draw_floor_opening(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """Something coming up through the floor on a spot: the floor cracks open there
        through the startup, and gapes while the blows come up out of it."""
        attack = fighter.attack
        target = attack.target
        progress = 1.0 if attack.phase else (attack.frame + 1) / max(1, attack.move.startup_f)
        size = round(attack.move.radius * 2 * (0.4 + 0.6 * progress))
        blit_shadow(surface, (target.x, target.y), size, max(3, size // 3))
        rng = random.Random(attack.serial)
        for _ in range(6):
            angle = rng.uniform(0, math.tau)
            reach = size * (0.45 + 0.35 * rng.random()) * progress
            end = target + Vec2(math.cos(angle) * reach, math.sin(angle) * reach * 0.45)
            pygame.draw.line(surface, OUTLINE, target.as_ints(), end.as_ints())

    def _draw_falling_beam(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """A beam coming straight down on a spot: a thread of light while it gathers,
        then the column itself, bright enough to wash the floor out."""
        attack, move = fighter.attack, fighter.attack.move
        aura = self.fighter_defs[fighter.index].aura
        target = attack.target
        top = Vec2(target.x, 0)
        if attack.phase == 0:
            progress = attack.frame / max(1, move.startup_f)
            pygame.draw.line(surface, shade(aura, 20), top.as_ints(), target.as_ints(), 1)
            ring = round(move.radius * (1.5 - 0.5 * progress))
            pygame.draw.circle(surface, shade(aura, -40), target.as_ints(), max(2, ring), 1)
            return
        width = max(4, round(move.radius * 0.6))
        pygame.draw.line(surface, OUTLINE, top.as_ints(), target.as_ints(), width + 4)
        pygame.draw.line(surface, aura, top.as_ints(), target.as_ints(), width)
        pygame.draw.line(surface, (255, 248, 230), top.as_ints(), target.as_ints(), width // 3 + 1)
        blit_glow(surface, radial_glow(round(move.radius * 1.6), shade(aura, -70)), target)
        burst = round(move.radius * (0.6 + 0.4 * min(1.0, attack.active_offset / 3)))
        pygame.draw.circle(surface, (255, 248, 230), target.as_ints(), burst, 2)

    def _draw_closing_lenses(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """Bubble lenses flying into a ring around a spot, then every one of them bending
        the sunlight onto what is standing in the middle."""
        attack, move = fighter.attack, fighter.attack.move
        target = attack.target - Vec2(0, 12)  # around the chest, not the ankles
        count = 8
        progress = 1.0
        if attack.phase == 0:
            progress = attack.frame / max(1, move.startup_f)
        radius = move.radius * (2.0 - 1.0 * progress)
        for i in range(count):
            angle = math.tau * i / count + self.tick * 0.05
            spot = target + Vec2.from_angle(angle, radius)
            pygame.draw.circle(surface, OUTLINE, spot.as_ints(), 4)
            pygame.draw.circle(surface, (196, 228, 244), spot.as_ints(), 3)
            surface.set_at((round(spot.x) - 1, round(spot.y) - 1), (255, 255, 255))
            if attack.phase > 0:
                beam = (255, 232, 150) if (self.tick + i) % 4 else (255, 255, 255)
                pygame.draw.line(surface, beam, spot.as_ints(), target.as_ints(), 1)
        if attack.phase > 0:
            blit_glow(surface, radial_glow(round(move.radius), (150, 120, 40)), target)
            pygame.draw.circle(surface, (255, 236, 170), target.as_ints(), 4)

    def _draw_closing_ankhs(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """Burning ankhs gathering in a ring around a spot, then closing on it."""
        attack, move = fighter.attack, fighter.attack.move
        target = attack.target - Vec2(0, 12)  # around the chest, not the ankles
        count = 6
        progress = 1.0
        if attack.phase == 0:
            progress = attack.frame / max(1, move.startup_f)
        radius = move.radius * (2.2 - 1.2 * progress)
        if attack.phase > 0:
            radius *= max(0.2, 1.0 - attack.active_offset / max(1, move.active_f))
        for i in range(count):
            angle = math.tau * i / count + self.tick * 0.06
            spot = target + Vec2.from_angle(angle, radius)
            vfx.draw_projectile(surface, "ankh", spot, target - spot, 6, (255, 120, 40))
        if attack.phase > 0:
            vfx.draw_flame_burst(surface, target, move.radius * 0.6, self.tick)

    def _draw_bubble_dome(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """A dome of bubbles swelling around a spot, and then it bursts."""
        attack, move = fighter.attack, fighter.attack.move
        target = attack.target - Vec2(0, 12)  # around the chest, not the ankles
        progress = 1.0
        if attack.phase == 0:
            progress = attack.frame / max(1, move.startup_f)
        radius = move.radius * (0.4 + 0.6 * progress)
        pygame.draw.circle(surface, (160, 200, 220), target.as_ints(), round(radius), 1)
        for i in range(10):
            angle = math.tau * i / 10 + self.tick * 0.07 + i
            lift = math.sin(self.tick * 0.1 + i) * 3
            spot = target + Vec2.from_angle(angle, radius * (0.55 + 0.45 * ((i % 3) / 2)))
            spot = Vec2(spot.x, spot.y - 4 - lift)
            size = 2 + i % 3
            pygame.draw.circle(surface, OUTLINE, spot.as_ints(), size + 1)
            pygame.draw.circle(surface, (210, 236, 248), spot.as_ints(), size)
            surface.set_at((round(spot.x) - 1, round(spot.y) - 1), (255, 255, 255))
        if attack.phase > 0:
            burst = round(radius * (1.0 + 0.5 * min(1.0, attack.active_offset / 3)))
            pygame.draw.circle(surface, (255, 255, 255), target.as_ints(), burst, 2)
            blit_glow(surface, radial_glow(round(radius), (60, 90, 110)), target)

    def _draw_ground_tentacles(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """Tentacles about to burst from the ground under the target: a ring that tightens,
        then the tentacles spike up."""
        attack, move = fighter.attack, fighter.attack.move
        aura = self.fighter_defs[fighter.index].aura
        target = attack.target
        if attack.phase == 0:
            progress = attack.frame / max(1, move.startup_f)
            radius = round(move.radius * (1.6 - 0.6 * progress))
            pygame.draw.circle(surface, shade(aura, -60), target.as_ints(), radius, 1)
            return
        rise = min(1.0, (attack.active_offset + 1) / 3)
        for i in range(5):
            angle = i * math.tau / 5 + 0.4
            root = target + Vec2(math.cos(angle) * move.radius * 0.6, math.sin(angle) * 4)
            tip = root + Vec2(math.cos(angle) * 3, -26 * rise)
            vfx.draw_reach(surface, root, tip, aura, move.fx, 2)

    def _draw_hazards_under(self, surface: pygame.Surface, match: Match) -> None:
        """On the floor, under everyone: the wreck of what fell, the shadow of what is
        about to, and spikes that have sprung."""
        hazards = match.arena.hazards
        for i, drop in enumerate(hazards.drops):
            if drop.wreck_left > 0 and drop.wreck_at is not None:
                vfx.draw_wreck(surface, drop.defn.look, drop.wreck_at, i * 31 + drop.turn)
            if drop.spot is not None:
                vfx.draw_drop_shadow(surface, drop.spot, drop.defn.radius, drop.warning)
        for obstacle in match.arena.obstacles:
            collapse = obstacle.collapse
            if obstacle.crumbling and collapse is not None and obstacle.fall_at is not None:
                # Its shadow reaching across the floor as it leans over.
                warning = 1.0 - obstacle.crumbling / max(1, collapse.delay_f)
                vfx.draw_drop_shadow(surface, obstacle.fall_at, collapse.radius, warning)
        for i, dust in enumerate(match.dusts):
            fade = dust.life / max(1, dust.defn.lifetime_f)
            seed = i * 17 + dust.owner
            if dust.defn.look == "rain":
                vfx.draw_rain_floor(surface, dust.pos, dust.defn.radius, fade, self.tick, seed)
            else:
                vfx.draw_dust(surface, dust.pos, dust.defn.radius, fade, seed)
        for lurker in hazards.lurkers:
            if lurker.target is not None:
                vfx.draw_churning(surface, lurker.target, lurker.warning, self.tick)
        for zone in hazards.zones:
            if zone.defn.look not in ("", "spikes"):
                continue  # a hole in the floor has nothing to spring
            if zone.sprung_left > 0 and zone.defn.rearm_f > 0:
                rect = pygame.Rect(
                    *(round(v) for v in (zone.defn.rect.x, zone.defn.rect.y)),
                    round(zone.defn.rect.w),
                    round(zone.defn.rect.h),
                )
                vfx.draw_spikes(surface, rect, zone.sprung_left / zone.defn.rearm_f)

    def _draw_hidden(self, surface: pygame.Surface, fighter: Fighter, match: Match) -> None:
        """A body that is not on screen still shows where it is: a mound of flesh running
        under the floor, or something moving under the skin of the one it got into."""
        if fighter.inside is not None:
            host = match.fighters[fighter.inside]
            height = self.fighter_views[host.index].height
            for i in range(3):
                phase = self.tick * 0.35 + i * 2.1
                spot = host.pos + Vec2(math.sin(phase) * 4, -height * (0.3 + 0.2 * i))
                radius = 3 + round(1.5 * (1 + math.sin(phase * 1.7)))
                pygame.draw.circle(surface, OUTLINE, spot.as_ints(), radius + 1)
                pygame.draw.circle(surface, FLESH, spot.as_ints(), radius)
                surface.set_at((round(spot.x) - 1, round(spot.y) - 1), FLESH_LIGHT)
            return
        if not hidden(fighter):
            return
        if fighter.vanished:
            # In the void: nothing to see but the air bending around a ball of nothing,
            # and the floor scored where it passes.
            pos = fighter.pos + Vec2(0, -12)
            wobble = (self.tick // 2) % 3
            for i, shade_ in enumerate((40, 28, 18)):
                radius = 9 - i * 2 + (wobble if i == 0 else 0)
                pygame.draw.circle(
                    surface, (shade_, shade_ - 8, shade_ + 6), pos.as_ints(), radius, 1
                )
            surface.set_at((round(pos.x) + 3, round(pos.y) - 4), (120, 110, 140))
            pygame.draw.line(
                surface,
                OUTLINE,
                (round(fighter.pos.x) - 5, round(fighter.pos.y)),
                (round(fighter.pos.x) + 5, round(fighter.pos.y)),
                1,
            )
            return
        # Under the floor: the ground heaves over him, and cracks behind.
        pos = fighter.pos
        bulge = 3 + (self.tick // 3) % 2
        pygame.draw.ellipse(surface, OUTLINE, (pos.x - 11, pos.y - 3 - bulge, 22, 7 + bulge))
        pygame.draw.ellipse(surface, MOUND, (pos.x - 10, pos.y - 2 - bulge, 20, 5 + bulge))
        pygame.draw.ellipse(surface, FLESH, (pos.x - 4, pos.y - 2 - bulge, 8, 3))
        for i in range(3):  # the floor cracking open around it
            angle = i * 2.1 + self.tick * 0.05
            tip = pos + Vec2(math.cos(angle) * 14, math.sin(angle) * 5)
            pygame.draw.line(surface, OUTLINE, pos.as_ints(), tip.as_ints(), 1)
        if self.tick % 4 == 0:
            self.fx.dust(pos, 3, 0.8, 2, (120, 108, 100), 14)

    def _draw_clash(self, surface: pygame.Surface, match: Match) -> None:
        clash = match.clash
        center = clash.pos + self.chest(None)
        # Flickering impact light where the two barrages meet, sparks flying off.
        flicker = 0.6 + 0.4 * ((self.tick // 2) % 2)
        blit_glow(surface, radial_glow(18, tuple(round(220 * flicker) for _ in range(3))), center)
        for i in range(10):
            a = self.tick * 0.5 + i * math.pi / 5
            end = center + Vec2.from_angle(a, 8 + (i * 7 + self.tick) % 10)
            pygame.draw.line(surface, OUTLINE, center.as_ints(), end.as_ints(), 3)
            pygame.draw.line(surface, (255, 250, 220), center.as_ints(), end.as_ints())
        self._draw_duel_bar(surface, match)

    def _draw_duel_bar(self, surface: pygame.Surface, match: Match) -> None:
        """Each side pushes the split point toward the other; time left underneath."""
        clash = match.clash
        width, height = 200, 8
        bar = pygame.Rect(0, 0, width, height)
        bar.center = (surface.get_width() // 2, 72)
        # balance -1 = player 1 winning: their color fills toward the right.
        split = bar.x + round(width / 2 * (1 - clash.balance))
        colors = [self.fighter_defs[i].color for i in range(2)]
        surface.fill(OUTLINE, bar.inflate(4, 4))
        surface.fill(colors[0], (bar.x, bar.y, split - bar.x, height))
        surface.fill(colors[1], (split, bar.y, bar.right - split, height))
        surface.fill((255, 255, 255), (split - 1, bar.y - 2, 2, height + 4))
        # Time left, as a thin line under the bar.
        left = round(width * clash.frames_left / clash.duration_f)
        surface.fill((255, 255, 255), (bar.x, bar.bottom + 3, left, 1))

    def _draw_projectile(self, surface: pygame.Surface, projectile, match: Match) -> None:
        aura = self.fighter_defs[projectile.owner].aura
        pos = projectile.pos + self.chest(projectile.owner) * 0.8
        if projectile.prop is not None:
            # A thrown prop: the prop itself flies, streaks behind it.
            obstacle = match.arena.obstacles[projectile.prop]
            self._draw_prop_at(surface, obstacle, pos)
            back = projectile.velocity.normalized() * -1
            for offset in (-3, 0, 3):
                side = Vec2(-back.y, back.x) * offset
                a, b = pos + side + back * 6, pos + side + back * 14
                pygame.draw.line(surface, (220, 214, 232), a.as_ints(), b.as_ints(), 1)
            return
        look = projectile.defn.look
        if look == "grenade":
            pos = projectile.pos + Vec2(0, -3)  # a grenade rolls on the ground
            if projectile.life < 30 and (projectile.life // 4) % 2 == 0:
                # About to blow: it blinks, a red glow under it.
                blit_glow(surface, radial_glow(10, (120, 20, 10)), (pos.x, pos.y))
        vfx.draw_projectile(surface, look, pos, projectile.velocity, projectile.radius, aura)

    def _follow_trails(self, match: Match) -> None:
        """Keep the last steps of every shot that curves (homing, steered, weaving), and
        greet each new shot: its sound, and a flash at the muzzle for a bullet."""
        live = {}
        sounded = False
        for projectile in match.projectiles:
            if id(projectile) not in self._seen_shots:
                self._seen_shots.add(id(projectile))
                if projectile.defn.sound and not sounded:
                    audio.play(projectile.defn.sound)  # one per step, however many fly
                    sounded = True
                if projectile.defn.look == "bullet":
                    start = projectile.pos + self.chest(projectile.owner) * 0.8
                    self.fx.muzzle_flash(start, projectile.velocity)
            defn = projectile.defn
            if not (defn.weave or defn.dodge or defn.steer or defn.homing):
                continue
            key = id(projectile)
            trail = self._trails.get(key, [])
            if not projectile.hanging:
                trail.append(projectile.pos + self.chest(projectile.owner) * 0.8)
            live[key] = trail[-TRAIL_LEN:]
        self._trails = live
        self._seen_shots &= {id(p) for p in match.projectiles}

    def _trail_color(self, projectile) -> tuple[int, int, int]:
        if projectile.defn.look == "bullet":
            return BULLET_TRAIL
        return self.fighter_defs[projectile.owner].aura

    def _draw_debug(self, surface: pygame.Surface, match: Match) -> None:
        """Hurt circles in blue, hit circles in red, projectiles in yellow (on the ground)."""
        for fighter in match.fighters:
            for center, radius in fighter.hurtboxes():
                pygame.draw.circle(surface, (80, 160, 255), center.as_ints(), round(radius), 1)
            for center, radius in fighter.hitboxes():
                pygame.draw.circle(surface, (255, 60, 60), center.as_ints(), round(radius), 1)
        for projectile in match.projectiles:
            pos, radius = projectile.pos.as_ints(), round(projectile.radius)
            pygame.draw.circle(surface, (255, 220, 60), pos, radius, 1)

    def _draw_prop_at(self, surface: pygame.Surface, obstacle, center: Vec2) -> None:
        """Draw an arena prop somewhere else than its place (held, or flying)."""
        from dataclasses import replace

        from jojo_arena.engine.geometry import Rect

        w, h = obstacle.rect.w, obstacle.rect.h
        moved = replace(obstacle, rect=Rect(center.x - w / 2, center.y - h / 2, w, h), flash=0)
        self.renderer.draw_obstacle(surface, moved)

    def _draw_wrapped_prop(
        self, surface: pygame.Surface, fighter: Fighter, obstacle, spot: Vec2
    ) -> None:
        """A prop carried by something that is not a hand: strands reach out to it, it
        hangs there, and they coil around it. Bruford's hair does this, and so would a
        Stand's tendrils."""
        view = self.fighter_views[fighter.index]
        color = self.fighter_defs[fighter.index].aura
        tendrils = fighter.kit.prop_hold == "tendrils"
        if tendrils:
            # They unravel from the Stand, not from a head of hair.
            if view.stand is not None:
                anchor = fighter.stand_spot() + Vec2(0, -view.stand.chest)
            else:
                anchor = fighter.pos + view.chest
        else:
            anchor = fighter.pos + Vec2(0, -view.height + 5)
        look = "tentacle" if tendrils else "hair"
        for i in range(3):
            side = (i - 1) * 3.0
            start = anchor + Vec2(side, i * 1.5)
            vfx.draw_reach(surface, start, spot + Vec2(side * 0.5, 2), color, look, 2)
        self._draw_prop_at(surface, obstacle, spot)
        # ...and the coils that close over it, drawn on top so it reads as held.
        half_w, half_h = obstacle.rect.w / 2 + 1, obstacle.rect.h / 2 + 1
        for i in (-1, 1):
            box = pygame.Rect(0, 0, round(half_w * 2), max(3, round(half_h)))
            box.center = (round(spot.x), round(spot.y + i * half_h * 0.45))
            pygame.draw.ellipse(surface, OUTLINE, box.inflate(2, 2), 3)
            pygame.draw.ellipse(surface, color, box, 1)

    def _draw_carried_props(self, surface: pygame.Surface, match: Match) -> None:
        """Props held over the head, and the key that picks up the nearest one."""
        reach = match.rules.throw_reach + match.rules.body_radius
        for fighter in match.fighters:
            view = self.fighter_views[fighter.index]
            if fighter.carrying is not None:
                obstacle = match.arena.obstacles[fighter.carrying]
                half = obstacle.rect.h / 2 + 1
                attack = fighter.attack
                wrapped = fighter.kit.prop_hold != "hands"
                if attack is not None and attack.move.name == "prop_swing":
                    # Swung: it comes round in front of him, at the end of the blow.
                    phase, spent, length = attack.phase_info()
                    swing = min(1.0, (spent + 1) / max(1, length)) if phase else 0.0
                    if phase == 2:
                        swing = max(0.0, 1.0 - (spent + 1) / max(1, length))
                    top = fighter.pos + attack.aim * (attack.move.reach * swing)
                    top += Vec2(0, -half - view.height * (1 - swing) * 0.9)
                    if wrapped:
                        self._draw_wrapped_prop(surface, fighter, obstacle, top)
                        continue
                    self._draw_prop_at(surface, obstacle, top)
                    continue
                if wrapped:
                    # Not over his head where nothing can be seen: held out behind him,
                    # at the end of the hair (or the tendrils), swaying as he moves.
                    back = -1.0 if fighter.facing.x >= 0 else 1.0
                    sway = math.sin(self.tick * 0.07 + fighter.index) * 2.0
                    spot = fighter.pos + Vec2(back * 22.0, -view.height * 0.55 + sway)
                    self._draw_wrapped_prop(surface, fighter, obstacle, spot)
                    continue
                if view.stand is not None:
                    # The Stand holds it up over its own head.
                    spot = fighter.stand_spot()
                    top = spot + Vec2(0, -view.stand.height - STAND_FLOAT - half)
                else:
                    top = fighter.pos + Vec2(0, -view.height - half - FighterView.lift(fighter))
                self._draw_prop_at(surface, obstacle, top)
                continue
            key = self.pose_keys[fighter.index]
            if not key or not fighter.can_act():
                continue
            near = [o for o in match.arena.obstacles if o.free]
            near = [o for o in near if o.rect.distance_to(fighter.pos) <= reach]
            if near:
                prop = min(near, key=lambda o: o.rect.distance_to(fighter.pos))
                x = round(prop.rect.center.x)
                y = round(prop.rect.top) - 20
                width = font.text_width(key) + 6
                draw_cap(surface, key, (x - width // 2, y))

    def _draw_remote(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """Remote control: the thread to the Stand, and the gauge while the key is held."""
        view = self.fighter_views[fighter.index]
        aura = self.fighter_defs[fighter.index].aura
        if fighter.remote and view.stand is not None:
            start = fighter.pos + view.chest
            end = fighter.remote_pos + Vec2(0, -view.stand.chest - 6)
            vfx.draw_reach(surface, start, end, shade(aura, -30), "tentacle", 1)
            return
        if fighter.remote:
            # A Stand with no body of its own (water): drawn where it has been sent.
            vfx.draw_water_stand(surface, fighter.remote_pos, self.tick)
            return
        hold = fighter.stand_hold_f
        need = fighter.rules.remote_hold_f
        if fighter.style.params.get("remote") and 4 < hold < need:
            center = (fighter.pos + view.chest).as_ints()
            box = pygame.Rect(0, 0, 26, 26)
            box.center = center
            end = math.pi / 2 + math.tau * hold / need
            pygame.draw.arc(surface, OUTLINE, box.inflate(2, 2), math.pi / 2, end, 3)
            pygame.draw.arc(surface, aura, box, math.pi / 2, end, 2)

    def _draw_reticle(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """Where an aimed move (a grapple) would go: the cursor, held within range."""
        if fighter.cursor is None:
            return
        reach = max((m.leap for m in fighter.kit.all_moves() if m.leap_to == "cursor"), default=0)
        if reach <= 0:
            return
        offset = fighter.cursor - fighter.pos
        if offset.length() > reach:
            offset = offset.normalized() * reach
        x, y = (fighter.pos + offset).as_ints()
        color = self.fighter_defs[fighter.index].aura
        pulse = 4 + (self.tick // 8) % 2
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a = (x + dx * 2, y + dy * 2)
            b = (x + dx * (2 + pulse), y + dy * (2 + pulse))
            pygame.draw.line(surface, OUTLINE, a, b, 3)
            pygame.draw.line(surface, color, a, b, 1)

    def _strike_origin(self, fighter: Fighter) -> Vec2:
        """Where blows come from on screen: the Stand's chest if it is out, else the body."""
        view = self.fighter_views[fighter.index]
        if view.stand_presence(fighter) > 0 and view.stand is not None:
            return fighter.stand_spot() + Vec2(0, -view.stand.chest - 6)
        return fighter.pos + view.chest

    def _draw_smear(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """A single blow (a fist, a foot, a Stand's punch) leaves the smear of its swing
        while it can hit: its sweep, in the color of whoever throws it."""
        attack = fighter.attack
        if fighter.state != State.ATTACK or attack is None or not attack.active:
            return
        move = attack.move
        if (
            move.hits > 1
            or move.projectile is not None
            or move.at_target
            or move.shape != "circle"
            or move.fx not in SMEAR_FX
            or fighter.frozen
            or fighter.vanished
        ):
            return
        spent = attack.active_offset / max(1, move.active_f)
        color = self.fighter_defs[fighter.index].aura
        heavy = move.damage >= 60 or move.knockback >= 4  # px/frame: a blow that sends far
        vfx.draw_smear(
            surface,
            self._strike_origin(fighter),
            attack.aim,
            move.reach + move.radius * 0.5,
            color,
            spent,
            heavy,
        )

    def _draw_rush(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """Rushes and clashes: a flurry of fists (or thrusts) a new spread every frame."""
        if fighter.frozen or fighter.vanished:
            return  # nothing to see of a body gone into a void
        attack = fighter.attack
        if fighter.state == State.ATTACK and attack is not None and attack.move.hits > 1:
            if not attack.active or attack.move.fx not in FLURRY_FX:
                return  # a storm, veins or cables draw themselves: no fists on top of them
            aim, length = attack.aim, attack.move.reach + attack.move.radius
            kind = FLURRY_KINDS.get(attack.move.fx, "fists")
            if attack.move.at_target:
                # The blows come up out of the floor under the spot, not from the user.
                color = self.fighter_defs[fighter.index].aura
                seed = self.tick * 13 + fighter.index * 7
                origin = attack.target + Vec2(0, 4)
                vfx.draw_flurry(
                    surface, origin, Vec2(0, -1), color, seed, attack.move.radius * 2, 12, kind
                )
                return
        elif fighter.state == State.CLASH:
            aim, length = fighter.facing, 26.0
            kind = "fists"
        else:
            return
        color = self._rush_color(fighter)
        seed = self.tick * 13 + fighter.index * 7
        origin = self._strike_origin(fighter)
        vfx.draw_flurry(surface, origin, aim, color, seed, length, 14, kind)

    def _rush_contact(self, fighter: Fighter) -> Vec2 | None:
        """Where a barrage being thrown right now pounds (None when there is none): a
        real barrage only, a few blows are not one."""
        attack = fighter.attack
        if (
            fighter.state != State.ATTACK
            or attack is None
            or not attack.active
            or attack.move.hits < RUSH_HITS
            or attack.move.fx not in FLURRY_FX
            or attack.move.at_target
            or fighter.frozen
        ):
            return None
        return self._strike_origin(fighter) + attack.aim * (attack.move.reach * 0.8)

    def _rush_color(self, fighter: Fighter) -> tuple[int, int, int]:
        """A barrage in its thrower's color; a barrage of the Ripple shines its gold."""
        attack = fighter.attack
        if attack is not None and attack.hamon:
            return HAMON_GOLD
        return self.fighter_defs[fighter.index].aura

    def _voice_of_move(self, fighter: Fighter) -> None:
        """A move with an effect of its own makes its own noise, once, as it goes active:
        the storm, the air stream, the gun, the veins. Impacts are not the only sound."""
        attack = fighter.attack
        key = (fighter.index, attack.serial) if attack is not None else None
        if attack is None or not attack.active or self._fx_voiced.get(fighter.index) == key:
            return
        self._fx_voiced[fighter.index] = key
        name = sounds.FX_SOUNDS.get(attack.move.fx)
        if name:
            audio.play(name)
        if attack.move.fx == "revolver":
            # A shot at point-blank: the flash at the muzzle and the bullet's streak.
            muzzle = fighter.pos + self.fighter_views[fighter.index].chest + attack.aim * 10
            self.fx.muzzle_flash(muzzle, attack.aim)
            self.fx.tracer(muzzle, muzzle + attack.aim * attack.move.reach)

    def _draw_reach(self, surface: pygame.Surface, fighter: Fighter) -> None:
        """A finger, tentacle or blade stretching out while the move is active."""
        attack = fighter.attack
        if fighter.state != State.ATTACK or attack is None or not attack.move.fx:
            return
        if attack.move.at_target:
            return  # drawn rising from the ground instead
        if attack.dest is not None and attack.phase == 0:
            # A grapple: the tentacle is anchored where the user is being pulled.
            view = self.fighter_views[fighter.index]
            color = self.fighter_defs[fighter.index].aura
            start, end = fighter.pos + view.chest, attack.dest + view.chest
            vfx.draw_reach(surface, start, end, color, attack.move.fx, 2)
            return
        if not attack.active and attack.move.fx not in HELD_FX:
            return  # a gun is held up through the whole move, not only while it hits
        move = attack.move
        view = self.fighter_views[fighter.index]
        aura = self.fighter_defs[fighter.index].aura
        if move.fx == "vortex":
            # The forearms spin up through the startup, then both funnels are out at
            # full length, then the air falls still again.
            phase, spent, length = attack.phase_info()
            grow = 1.0
            if phase == 0:
                grow = (spent + 1) / max(1, length)
            elif phase == 2:
                grow = max(0.0, 1.0 - 2.0 * (spent + 1) / max(1, length))
            origin = fighter.pos + view.chest
            vfx.draw_vortices(
                surface,
                origin,
                attack.aim,
                self.tick,
                move.reach + 10,
                aura,
                grow,
                14 + move.radius * 0.9,
            )
            return
        if move.fx == "explosion":
            return  # a burst of effects as it goes off (see _observe), nothing held
        if move.fx == "shock":
            # A blow into the floor: it travels out along the ground, not out of a fist.
            grow = min(1.0, (attack.active_offset + 1) / max(1, move.active_f))
            vfx.draw_shock(surface, fighter.pos, move.radius * (0.4 + 0.6 * grow), self.tick, aura)
            return
        if move.fx == "wind_beam":
            # The horn is the barrel: it fires from the head, not from the hands.
            horn = fighter.pos + Vec2(attack.aim.x * 3, -view.height + 4)
            vfx.draw_wind_beam(surface, horn, attack.aim, move.reach, self.tick, aura)
            return
        if move.fx == "blade_fan":
            hands = fighter.pos + view.chest
            vfx.draw_blade_fan(
                surface, hands, attack.aim, move.reach, max(12.0, move.radius), self.tick, aura
            )
            return
        if move.fx == "cables":
            hands = fighter.pos + view.chest
            spread = max(10.0, move.radius * 1.5)
            vfx.draw_cables(surface, hands, attack.aim, move.reach, spread, self.tick)
            return
        if move.fx == "blood_jet":
            vein = fighter.pos + view.chest
            vfx.draw_blood_jet(surface, vein, attack.aim, move.reach, self.tick)
            return
        if move.fx == "flame_jet":
            nozzle = fighter.pos + view.chest + attack.aim * 6
            vfx.draw_flame_jet(surface, nozzle, attack.aim, move.reach, self.tick)
            return
        if move.fx == "gun":
            hip = fighter.pos + view.chest + Vec2(0, 3)
            vfx.draw_gun(surface, hip, attack.aim, self.tick)
            return
        if move.fx == "sand_dome":
            vfx.draw_sand_dome(surface, fighter.pos, 16, self.tick)
            return
        if move.fx == "water_shell":
            # Water wrapped all round the body.
            center = fighter.strike_origin() + Vec2(0, -8)
            vfx.draw_water_shell(surface, center, move.radius, self.tick)
            return
        if move.fx == "flame_burst":
            # Fire out of the whole body, all round where the blow is centred.
            grow = min(1.0, (attack.active_offset + 1) / 3)
            center = fighter.strike_origin() + attack.aim * move.reach + Vec2(0, -10)
            vfx.draw_flame_burst(surface, center, move.radius * (0.5 + 0.5 * grow), self.tick)
            return
        if move.fx == "beam":
            # From the eyes, straight ahead, at once.
            eyes = fighter.pos + Vec2(attack.aim.x * 2, -view.height + 9)
            tip = eyes + attack.aim * move.reach
            width = 2 if move.radius > 4 else 1
            vfx.draw_reach(surface, eyes, tip, aura, "beam", width)
            return
        if view.stand_presence(fighter) > 0 and view.stand is not None:
            start = fighter.stand_spot() + Vec2(0, -view.stand.chest - 6)
        elif fighter.remote:
            start = fighter.remote_pos + Vec2(0, -14)  # a Stand with no body, sent away
        else:
            start = fighter.pos + view.chest
        grow = min(1.0, (attack.active_offset + 1) / 3)
        base = start if fighter.remote and view.stand is None else fighter.pos + view.chest
        tip = base + attack.aim * (move.reach * grow)
        if move.fx == "fire_rope":
            vfx.draw_fire_rope(surface, start, tip, self.tick)
            return
        width = 3 if move.reach > 40 else 2
        vfx.draw_reach(surface, start, tip, aura, move.fx, width)

    def _draw_cage(self, surface: pygame.Surface, match: Match) -> None:
        """The ring of chains on the floor, a stake in the middle, a chain to each neck."""
        cage = match.arena.cage
        links = max(12, round(cage.radius * 0.5))
        for i in range(links):
            a = cage.center + Vec2.from_angle(math.tau * i / links, cage.radius) * 1.0
            b = cage.center + Vec2.from_angle(math.tau * (i + 1) / links, cage.radius)
            a, b = Vec2(a.x, cage.center.y + (a.y - cage.center.y) * 0.7), b
            b = Vec2(b.x, cage.center.y + (b.y - cage.center.y) * 0.7)
            vfx.draw_chain(surface, a, b)
        stake = cage.center.as_ints()
        pygame.draw.rect(surface, (23, 18, 31), (stake[0] - 2, stake[1] - 9, 5, 11))
        surface.fill((120, 110, 100), (stake[0] - 1, stake[1] - 8, 3, 9))
        for fighter in match.fighters:
            neck = fighter.pos + Vec2(0, -self.fighter_views[fighter.index].height + 12)
            vfx.draw_chain(surface, cage.center + Vec2(0, -7), neck, sag=6)

    def _draw_spark(self, surface: pygame.Surface, spark: Spark) -> None:
        k = spark.life / spark.max_life
        glow_color = tuple(round(c * k) for c in spark.color)
        blit_glow(
            surface, radial_glow(max(2, round(spark.size * (1.5 - k))), glow_color), spark.pos
        )
        length = spark.size * (1.2 - k * 0.6)
        for i in range(spark.rays):
            a = spark.angle + i * 2 * math.pi / spark.rays
            start = spark.pos + Vec2.from_angle(a, length * 0.4)
            end = spark.pos + Vec2.from_angle(a, length)
            pygame.draw.line(surface, (255, 255, 230), start.as_ints(), end.as_ints())
