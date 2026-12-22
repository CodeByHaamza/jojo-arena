"""How a fight ends when it ends in style.

A **Situation Finish** (All-Star Battle R's Dramatic Finish): the ultimate that wins the
whole fight sends the loser toward a spot of the arena, and they are thrown into it -
out through the hole in the wall of DIO's mansion, under a road roller on the Cairo
bridge, into the water tower on the rooftops. Then, or straight after a knockout by a
Great Heat Attack or by the arena itself, the picture freezes under a colour filter and
the "To Be Continued" arrow slides in (the anime's cliffhanger, drawn here in pixels).

These scenes only draw: the fight is already decided, the simulation knows nothing of
them but how long they last (`combat.rounds.Finish`).
"""

from __future__ import annotations

import math
import random

import pygame

from jojo_arena.combat.cutscene import Cutscene
from jojo_arena.combat.match import Match
from jojo_arena.combat.rounds import Finish
from jojo_arena.engine import audio, font
from jojo_arena.engine.effects import blit_glow, blit_shadow, radial_glow
from jojo_arena.engine.geometry import Vec2
from jojo_arena.stages.cairo_rooftops import CLOCK_FACE, draw_water_tower
from jojo_arena.ui import sfx, vfx
from jojo_arena.ui.cutscenes import SCREEN, CutscenePlayer, draw_road_roller

OUTLINE = (23, 18, 31)
DAYLIGHT = (255, 244, 214)
ASH = (196, 190, 180)
WATER = (86, 120, 156)
WATER_LIGHT = (176, 206, 230)
TANK = (120, 130, 144)
EMERALD = (90, 230, 140)
GLASS = (230, 240, 236)
BRICK = (150, 80, 58)
ROAD = (104, 98, 96)


def _ease_out(t: float) -> float:
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 2


class FinishScene(CutscenePlayer):
    """What the three Situation Finishes share: the loser thrown along an arc to the
    arena's spot, the winner standing where the fight ended."""

    FLIGHT = 40  # frames the throw takes

    def __init__(self, view, match: Match, finish: Finish, seed: int) -> None:
        scene = Cutscene(
            finish.look, finish.winner, finish.loser, finish.length_f, finish.length_f, None, seed
        )
        super().__init__(view, match, scene)
        self.finish = finish
        self.length = finish.length_f
        self.spot = match.arena.finish.spot if match.arena.finish else self.v.copy()

    # The loser's flight -----------------------------------------------------------------

    def target_spot(self) -> Vec2:
        """Where the throw ends (on the floor)."""
        return self.spot

    def flight(self, f: int) -> tuple[Vec2, float]:
        """Where the loser is on its way: the spot on the floor under it, and how high."""
        t = _ease_out(f / self.FLIGHT)
        end = self.target_spot()
        ground = self.v + (end - self.v) * t
        return ground, math.sin(math.pi * min(1.0, f / self.FLIGHT)) * 26

    def loser_image(self) -> tuple[pygame.Surface, tuple[int, int]]:
        """The loser's hurt frame, and its anchor (the feet)."""
        from jojo_arena.ui.fight_view import FighterView

        view = self.fighter_view(self.scene.target)
        name, _ = FighterView.resolve(view.sprites, "hurt")
        face_right = self.side < 0
        image = view.sprites.frame(name, "right", not face_right, 0)
        ax, ay = view.sprites.anchor
        if not face_right:
            ax = image.get_width() - 1 - ax
        return image, (ax, ay)

    def draw_winner(self, world: pygame.Surface, f: int) -> None:
        anim = "pose" if f > self.FLIGHT + 20 else "idle"
        frame = (f // 20) if anim == "pose" else self.idle_frame(self.scene.user, f)
        self.body(world, self.scene.user, self.u, anim, frame, self.side > 0)

    def camera(self, f: int) -> tuple[Vec2, int]:
        if f < self.FLIGHT:
            ground, lift = self.flight(f)
            return ground + Vec2(0, -20 - lift), 2
        return self.target_spot() + Vec2(0, -24), 2

    def _letterbox(self, surface: pygame.Surface, f: int) -> None:
        """Thin bars: a wall hole is at the very top of the room, the water tower at the
        bottom."""
        grow = min(1.0, f / 8)
        bar = round(10 * grow)
        if bar:
            surface.fill((0, 0, 0), (0, 0, SCREEN[0], bar))
            surface.fill((0, 0, 0), (0, SCREEN[1] - bar, SCREEN[0], bar))


# DIO's mansion: out through the hole in the wall -----------------------------------------


class WallHole(FinishScene):
    """Thrown out through the opening in the wall into broad daylight: a vampire turns to
    ash in it, anyone else falls out of sight."""

    def __init__(self, view, match: Match, finish: Finish, seed: int) -> None:
        super().__init__(view, match, finish, seed)
        self.hole = Vec2(self.spot.x, 20)
        natures = match.rules.sun_undead_natures
        self.undead = self.target.kit.nature in natures and not self.target.sun_proof
        self.pixels: list[tuple[int, int]] | None = None

    def target_spot(self) -> Vec2:
        return self.hole

    def camera(self, f: int) -> tuple[Vec2, int]:
        if f < self.FLIGHT:
            t = _ease_out(f / self.FLIGHT)
            return self.v + (Vec2(self.hole.x, self.HOLE_FEET) - self.v) * t + Vec2(0, -10), 2
        if f < 150:
            return self.hole + Vec2(0, 34), 2
        return Vec2(240, 135), 1

    def cue(self, f: int) -> None:
        fx, words = self.fx, self.world_words
        if f == self.FLIGHT:
            # Through the wall: bricks and plaster burst out, the light pours in.
            for i in range(14):
                push = Vec2.from_angle(math.tau * i / 14, 1.6)
                fx.add(
                    vfx.Debris(
                        self.hole + Vec2(0, 18),
                        Vec2(push.x, abs(push.y) * 0.6),
                        self.rng.uniform(1.0, 2.6),
                        3,
                        BRICK,
                        60,
                    )
                )
            fx.dust(self.hole + Vec2(0, 16), 16, 2.2, 5, (170, 150, 130), 30)
            words.add(sfx.BAAN, self.hole + Vec2(-34, 44), "ko", 2, 50, 0.2, 2)
            self.flash, self.shake = 6, 14
            audio.play("boom")
        if self.undead and f == self.FLIGHT + 10:
            words.add(sfx.SIZZLE * 2, self.hole + Vec2(36, 30), "white", 1, 90, 0.2, 1)
            audio.play("burn") or audio.play("hit")
        if self.undead and self.FLIGHT + 10 <= f < self.FLIGHT + 100 and f % 3 == 0:
            spot = self.hole + Vec2(self.rng.uniform(-8, 8), self.rng.uniform(-14, 6))
            fx.add(
                vfx.Debris(
                    spot,
                    Vec2(self.rng.uniform(-0.4, 0.4), -0.3),
                    self.rng.uniform(0.6, 1.6),
                    1,
                    ASH,
                    50,
                )
            )
        if not self.undead and f == self.FLIGHT + 46:
            # Far below, out of sight: the fall ends.
            words.add(sfx.DOGO, self.hole + Vec2(26, 8), "impact", 1, 40, 0.2, 1)
            audio.play("hit")

    # Far into the wall the body is half its size: it fits the hole, and reads as gone
    # away from us, out of the room.
    FAR = 0.5
    HOLE_FEET = 32  # where its feet are once it is in the hole

    def scene_draw(self, world: pygame.Surface, f: int) -> None:
        self.draw_winner(world, f)
        blit_glow(world, radial_glow(30, (90, 80, 50)), self.hole + Vec2(0, 14))
        image, anchor = self.loser_image()
        if f < self.FLIGHT:
            t = _ease_out(f / self.FLIGHT)
            feet = self.v + (Vec2(self.hole.x, self.HOLE_FEET) - self.v) * t
            lift = math.sin(math.pi * min(1.0, f / self.FLIGHT)) * 20
            self._blit_scaled(world, image, anchor, feet + Vec2(0, -lift), 1 - (1 - self.FAR) * t)
            return
        after = f - self.FLIGHT
        feet = Vec2(self.hole.x, self.HOLE_FEET)
        if self.undead:
            # Caught in the light: the body goes white and crumbles from the edges in.
            gone = min(1.0, after / 90)
            self._blit_scaled(world, self._crumbled(image, gone), anchor, feet, self.FAR)
            blit_glow(world, radial_glow(24, (120, 110, 80)), self.hole + Vec2(0, 6))
            return
        if after < 40:
            # Out through it and falling away outside: smaller and smaller, then gone.
            scale = self.FAR * max(0.1, 1 - after / 40)
            self._blit_scaled(world, image, anchor, feet + Vec2(after * 0.2, -after * 0.25), scale)

    @staticmethod
    def _blit_scaled(world, image, anchor, feet: Vec2, scale: float) -> None:
        """The sprite at `scale`, its feet (the anchor) at `feet`."""
        ax, ay = anchor
        size = (max(1, round(image.get_width() * scale)), max(1, round(image.get_height() * scale)))
        small = image if scale == 1 else pygame.transform.scale(image, size)
        world.blit(small, (round(feet.x - ax * scale), round(feet.y - ay * scale)))

    def _crumbled(self, image: pygame.Surface, gone: float) -> pygame.Surface:
        """The sprite, whitened by the sun and with `gone` of its pixels turned to ash."""
        body = image.copy()
        if self.pixels is None:
            width, height = image.get_size()
            opaque = [
                (x, y) for y in range(height) for x in range(width) if image.get_at((x, y)).a > 0
            ]
            # Outside in: the pixels farthest from the middle go first.
            mx, my = width / 2, height / 2
            opaque.sort(
                key=lambda p: (
                    -(((p[0] - mx) ** 2 + (p[1] - my) ** 2) ** 0.5)
                    + random.Random(p[0] * 97 + p[1]).uniform(0, 12)
                )
            )
            self.pixels = opaque
        # Whiter as it burns: only the colour of its pixels changes, not what is see-through.
        light = min(1.0, gone * 2)
        white = pygame.Surface(body.get_size())
        white.fill(tuple(round(c * light) for c in (255, 240, 210)))
        body.blit(white, (0, 0), special_flags=pygame.BLEND_RGB_MAX)
        for x, y in self.pixels[: round(len(self.pixels) * gone)]:
            body.set_at((x, y), (0, 0, 0, 0))
        return body


# The Cairo bridge: the road roller ---------------------------------------------------------


class RoadRollerCrush(FinishScene):
    """Thrown to the end of the bridge where the car burns; a shadow grows over them, a
    road roller comes down - and the moment it lands is not shown."""

    DROP = 120  # it lands on this frame
    HIGH = 300

    def target_spot(self) -> Vec2:
        bounds = self.match.arena.bounds.rect
        return Vec2(
            max(bounds.left + 30, self.spot.x + 20), self.v.y + (self.spot.y - self.v.y) * 0.4
        )

    def height(self, f: int) -> float:
        t = min(1.0, max(0.0, (f - self.FLIGHT) / (self.DROP - self.FLIGHT)))
        return self.HIGH * (1 - t * t)

    def camera(self, f: int) -> tuple[Vec2, int]:
        end = self.target_spot()
        if f < self.FLIGHT:
            return super().camera(f)
        if f < self.DROP:
            return end + Vec2(0, -30), 2
        return Vec2(170, 140), 1  # the cut: the bridge from afar, the road roller on it

    def cue(self, f: int) -> None:
        end, fx, words = self.target_spot(), self.fx, self.world_words
        if f == self.FLIGHT:
            fx.dust(end, 10, 1.6, 4)
            audio.play("hit")
        if f == self.FLIGHT + 14:
            self.words.add(sfx.DODODO, Vec2(380, 220), "menace", 2, 70, 0.2, 1)
        if f == self.DROP:
            self.flash, self.shake = 10, 22
            audio.play("boom")
        if f == self.DROP + 4:
            words.add(sfx.DOGO, end + Vec2(46, -48), "impact", 3, 60, 0.2, 2)
            fx.dust(end, 22, 3.0, 6, (120, 110, 104), 40)
            for i in range(12):
                push = Vec2.from_angle(math.tau * i / 12 + self.rng.uniform(-0.2, 0.2), 1.8)
                fx.add(
                    vfx.Debris(
                        end, Vec2(push.x, push.y * 0.5), self.rng.uniform(1.5, 3.2), 3, ROAD, 80
                    )
                )
        if f > self.DROP + 10 and f % 4 == 0:
            fx.smoke_column(end + Vec2(0, -12), 22)

    def scene_draw(self, world: pygame.Surface, f: int) -> None:
        end = self.target_spot()
        self.draw_winner(world, f)
        right = self.side < 0
        if f < self.FLIGHT:
            ground, lift = self.flight(f)
            image, (ax, ay) = self.loser_image()
            world.blit(image, (round(ground.x) - ax, round(ground.y - lift) - ay))
            return
        if f < self.DROP:
            height = self.height(f)
            size = round(14 + 34 * (1 - height / self.HIGH))
            blit_shadow(world, (end.x, end.y), size * 2, max(4, size // 2))
            image, _ = self.loser_image()
            lying = pygame.transform.rotate(image, 90 if right else -90)
            world.blit(lying, lying.get_rect(center=(round(end.x), round(end.y) - 6)))
            if height < 270:
                draw_road_roller(world, end + Vec2(0, -height), right, 0.0)
            return
        crack = min(1.0, (f - self.DROP) / 60) * 0.5
        draw_road_roller(world, end + Vec2(0, 2), right, crack)


# The Cairo rooftops: the water tower --------------------------------------------------------


class WaterTower(FinishScene):
    """Thrown off the edge of the roof: the picture cuts to the next building, where they
    come tumbling in and burst the water tower open, and stay in it, water pouring out.
    Kakyoin, there, fires his last Emerald Splash into the clock across the roofs."""

    CUT = 30  # off the edge of the roof: the next building
    IMPACT = 60
    LAST_SHOT = 112  # Kakyoin's emeralds leave his hand...
    SHATTER = 152  # ...and break the clock
    FOOT = (350, 230)  # the water tower stands here on the next roof
    WIDTH, TANK_H, LEG_H = 84, 52, 62
    CLOCK = Vec2(97, 72)  # the clock face of the tower across the roofs
    ROOF = 228  # the top of the next building's roof

    def __init__(self, view, match: Match, finish: Finish, seed: int) -> None:
        super().__init__(view, match, finish, seed)
        fx, fy = self.FOOT
        top = fy - self.LEG_H - self.TANK_H
        self.hole = pygame.Rect(0, 0, 34, 26)
        self.hole.center = (fx - 8, top + 32)
        self.kakyoin = self.view.fighter_defs[self.scene.target].id == "kakyoin"
        self.backdrop = self._build_backdrop()

    def _build_backdrop(self) -> pygame.Surface:
        """The night over Cairo seen from the next roof: the sky, the town far off, the
        clock tower across the roofs."""
        sky = pygame.Surface(SCREEN)
        for y in range(SCREEN[1]):
            t = y / SCREEN[1]
            color = (round(14 + 26 * t), round(12 + 18 * t), round(30 + 30 * t))
            sky.fill(color, (0, y, SCREEN[0], 1))
        rng = random.Random(5)
        for _ in range(60):
            sky.set_at((rng.randrange(SCREEN[0]), rng.randrange(120)), (200, 200, 220))
        town = (30, 26, 48)
        x = 0
        while x < SCREEN[0]:  # the town: flat roofs, a dome, a minaret, lit windows
            w, h = rng.randint(24, 52), rng.randint(40, 110)
            sky.fill(town, (x, self.ROOF - h, w, h))
            if rng.random() < 0.25:
                pygame.draw.circle(sky, town, (x + w // 2, self.ROOF - h), w // 3)
            if rng.random() < 0.15:
                sky.fill(town, (x + w // 2 - 2, self.ROOF - h - 30, 4, 30))
            for wy in range(self.ROOF - h + 6, self.ROOF - 6, 8):
                for wx in range(x + 4, x + w - 4, 7):
                    if rng.random() < 0.18:
                        sky.fill((255, 210, 120), (wx, wy, 2, 3))
            x += w + rng.randint(0, 6)
        # The clock tower: stone, its lit face, the roof of its belfry.
        tower = pygame.Rect(78, 52, 38, self.ROOF - 52)
        sky.fill(OUTLINE, tower.inflate(2, 0))
        sky.fill((96, 86, 84), tower)
        sky.fill((120, 108, 100), (tower.x + 3, tower.y, 6, tower.h))
        sky.fill((72, 64, 66), (tower.right - 7, tower.y, 7, tower.h))
        cap = [(tower.x - 4, tower.y), (tower.centerx, tower.y - 22), (tower.right + 4, tower.y)]
        pygame.draw.polygon(sky, OUTLINE, cap)
        pygame.draw.polygon(sky, (70, 60, 66), [(cx, cy + 1) for cx, cy in cap])
        blit_glow(sky, radial_glow(22, (90, 80, 50)), self.CLOCK)
        self._draw_clock(sky, broken=False)
        # The next building's roof, under the water tower.
        sky.fill((96, 88, 82), (0, self.ROOF, SCREEN[0], SCREEN[1] - self.ROOF))
        sky.fill((128, 118, 108), (0, self.ROOF, SCREEN[0], 2))
        sky.fill(OUTLINE, (0, self.ROOF - 1, SCREEN[0], 1))
        for sx in range(0, SCREEN[0], 32):
            sky.fill((84, 76, 72), (sx, self.ROOF + 2, 1, SCREEN[1] - self.ROOF))
        return sky

    def _draw_clock(self, surface: pygame.Surface, broken: bool) -> None:
        """The clock's face. Whole, it says 5:15, the time on it when Kakyoin died in the
        manga (JoJo Wiki, "Stardust Crusaders - Episode 46": the OVA moved it to 7:00)."""
        c = (round(self.CLOCK.x), round(self.CLOCK.y))
        pygame.draw.circle(surface, OUTLINE, c, 12)
        if broken:
            pygame.draw.circle(surface, (40, 44, 52), c, 11)
            for k in range(7):
                tip = self.CLOCK + Vec2.from_angle(math.tau * k / 7 + 0.4, 11)
                pygame.draw.line(surface, GLASS, c, (round(tip.x), round(tip.y)), 1)
            return
        pygame.draw.circle(surface, CLOCK_FACE, c, 11)
        for k in range(12):
            mark = self.CLOCK + Vec2.from_angle(math.tau * k / 12, 9)
            surface.set_at((round(mark.x), round(mark.y)), OUTLINE)
        minute = self.CLOCK + Vec2.from_angle(0.0, 8)  # a quarter past
        hour = self.CLOCK + Vec2.from_angle(math.radians(157.5 - 90), 5)  # past five
        pygame.draw.line(surface, OUTLINE, c, (round(minute.x), round(minute.y)), 1)
        pygame.draw.line(surface, OUTLINE, c, (round(hour.x), round(hour.y)), 2)

    def target_spot(self) -> Vec2:
        bounds = self.match.arena.bounds.rect
        return Vec2(bounds.right + 50, self.v.y - 16)  # off the edge of the roof

    def camera(self, f: int) -> tuple[Vec2, int]:
        if f < self.CUT:
            ground, lift = self.flight(f)
            return ground + Vec2(0, -20 - lift), 2
        return Vec2(240, 135), 1  # the next roof, the whole of it

    def flight(self, f: int) -> tuple[Vec2, float]:
        t = _ease_out(f / self.CUT)
        ground = self.v + (self.target_spot() - self.v) * t
        return ground, math.sin(math.pi * min(1.0, f / self.CUT)) * 30

    def cue(self, f: int) -> None:
        fx, words = self.fx, self.world_words
        hole = Vec2(*self.hole.center)
        if f == self.IMPACT:
            for i in range(18):
                push = Vec2.from_angle(math.tau * i / 18, 2.2)
                fx.add(
                    vfx.Debris(
                        Vec2(hole.x, self.ROOF),
                        Vec2(push.x, push.y * 0.4),
                        self.rng.uniform(2.0, 4.5),
                        2,
                        WATER_LIGHT if i % 3 else TANK,
                        60,
                    )
                )
            fx.add(vfx.Ring(hole, WATER_LIGHT, 4.5, 20, 3))
            words.add(sfx.BAAN, hole + Vec2(-70, -36), "ko", 3, 60, 0.2, 2)
            self.flash, self.shake = 6, 16
            audio.play("boom")
            audio.play("splat")
        if not self.kakyoin:
            return
        if f == self.LAST_SHOT:
            hand = hole + Vec2(-10, -12)
            for i in range(9):
                fx.add(_Emerald(hand, self.CLOCK, i * 3))
            audio.play("whoosh")
        if f == self.SHATTER:
            for i in range(12):
                push = Vec2.from_angle(math.tau * i / 12, 1.4)
                color = GLASS if i % 2 else EMERALD
                fx.add(
                    vfx.Debris(
                        self.CLOCK + Vec2(0, 40),
                        Vec2(push.x, push.y * 0.5),
                        self.rng.uniform(1.5, 3.0),
                        2,
                        color,
                        60,
                    )
                )
            fx.add(vfx.Ring(self.CLOCK, EMERALD, 3.0, 22, 2))
            words.add(sfx.BAKI, self.CLOCK + Vec2(30, -14), "impact", 2, 60, 0.2, 2)
            self.words.add(sfx.MENACE * 4, Vec2(240, 250), "menace", 2, 80, 0.15, 1)
            self.shake = 8
            audio.play("hit")

    def scene_draw(self, world: pygame.Surface, f: int) -> None:
        if f < self.CUT:
            # Still on the roof: thrown over its edge.
            self.draw_winner(world, f)
            ground, lift = self.flight(f)
            image, (ax, ay) = self.loser_image()
            world.blit(image, (round(ground.x) - ax, round(ground.y - lift) - ay))
            return
        world.blit(self.backdrop, (0, 0))
        if self.kakyoin and f >= self.SHATTER:
            self._draw_clock(world, broken=True)
        image, (ax, ay) = self.loser_image()
        if f < self.IMPACT:
            draw_water_tower(world, self.FOOT, self.WIDTH, self.TANK_H, self.LEG_H)
            # In from the side, tumbling.
            t = (f - self.CUT) / (self.IMPACT - self.CUT)
            start, end = Vec2(-30, 150), Vec2(*self.hole.center)
            spot = start + (end - start) * t + Vec2(0, -50 * math.sin(math.pi * t))
            turned = pygame.transform.rotate(image, 90 * ((f // 5) % 4))
            world.blit(turned, turned.get_rect(center=(round(spot.x), round(spot.y))))
            return
        # Burst open: the body sunk in the tank to the waist, the water pouring out.
        after = f - self.IMPACT
        draw_water_tower(world, self.FOOT, self.WIDTH, self.TANK_H, self.LEG_H, self.hole)
        cx, cy = self.hole.center
        world.blit(image, (cx - ax, cy + 18 - ay))
        lip = pygame.Rect(0, cy + 2, SCREEN[0], self.FOOT[1] - cy)
        world.set_clip(lip)
        draw_water_tower(world, self.FOOT, self.WIDTH, self.TANK_H, self.LEG_H)
        world.set_clip(None)
        for k in range(self.hole.left + 1, self.hole.right - 2, 4):  # torn metal, bent in
            pygame.draw.polygon(world, OUTLINE, [(k, cy + 2), (k + 4, cy + 2), (k + 2, cy - 2)])
        jets = (
            (Vec2(self.hole.left + 2, cy + 3), -1),
            (Vec2(self.hole.right - 3, cy + 3), 1),
            (Vec2(cx, cy + 4), 0),
            (Vec2(cx + 28, cy + 14), 1),
        )
        for start, side in jets:
            points = []
            for k in range(10):
                t = k / 9
                wobble = ((after + k * 3) % 5) * 0.3
                drop = start + Vec2(side * t * 22 + wobble, t * t * (self.ROOF - start.y))
                points.append((round(drop.x), round(drop.y)))
            pygame.draw.lines(world, WATER, False, points, 3)
            pygame.draw.lines(world, WATER_LIGHT, False, points[::2], 1)
        puddle = min(1.0, after / 90)
        vfx.draw_water_puddle(world, Vec2(cx, self.ROOF + 6), 10 + 16 * puddle, f)


class _Emerald(vfx.Effect):
    """One emerald of the last Emerald Splash, flying from his hand to the clock."""

    def __init__(self, start: Vec2, end: Vec2, delay: int) -> None:
        super().__init__(44 + delay)
        self.start, self.end, self.delay = start, end, delay

    def draw(self, surface: pygame.Surface) -> None:
        t = (self.age - self.delay) / 40
        if not 0 <= t <= 1:
            return
        arc = Vec2(0, -30 * math.sin(math.pi * t))
        spot = self.start + (self.end - self.start) * t + arc
        direction = self.end - self.start
        vfx.draw_projectile(surface, "gem", spot, direction, 3, EMERALD)
        blit_glow(surface, radial_glow(6, (20, 90, 40)), spot)


FINISHES = {"wall_hole": WallHole, "road_roller": RoadRollerCrush, "water_tower": WaterTower}


def make_finish(view, match: Match, finish: Finish, seed: int) -> FinishScene | None:
    scene = FINISHES.get(finish.look)
    return scene(view, match, finish, seed) if scene is not None else None


# To Be Continued ---------------------------------------------------------------------------

ARROW = (78, 58, 38)
ARROW_EDGE = (238, 218, 168)
FILTER = (255, 214, 150)  # the warm colour the frozen picture takes
TBC_TEXT = "TO BE CONTINUED"


class ToBeContinued:
    """The frozen last picture, tinted, and the arrow pointing left with the words in it,
    sliding in from the right to the bottom left corner."""

    SLIDE = 24

    def __init__(self, picture: pygame.Surface) -> None:
        frozen = picture.copy()
        grey = pygame.transform.grayscale(frozen)
        tint = pygame.Surface(frozen.get_size())
        tint.fill(FILTER)
        grey.blit(tint, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        self.picture = grey
        self.f = 0

    def update(self) -> None:
        self.f += 1

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.picture, (0, 0))
        width = font.text_width(TBC_TEXT, 2) + 34
        height = 26
        t = _ease_out(self.f / self.SLIDE)
        x = round(SCREEN[0] + 10 + (14 - SCREEN[0] - 10) * t)
        y = SCREEN[1] - height - 16
        tip = 14  # the point of the arrow, on its left
        points = [
            (x, y + height // 2),
            (x + tip, y),
            (x + width, y),
            (x + width, y + height),
            (x + tip, y + height),
        ]
        pygame.draw.polygon(surface, OUTLINE, [(px + 1, py + 1) for px, py in points])
        pygame.draw.polygon(surface, ARROW, points)
        pygame.draw.polygon(surface, ARROW_EDGE, points, 2)
        font.draw(surface, TBC_TEXT, (x + tip + 8, y + 6), ARROW_EDGE, scale=2)
