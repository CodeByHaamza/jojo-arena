"""The Egyptian desert at midday: sand rippled by the wind, soft dunes, the patch where Geb
sank the buggy, the Speedwagon Foundation's helicopter in pieces, rocks, a canteen; beyond
the edge, dunes to the horizon, the hill N'Doul listens from, and mirages trembling in the
heat. Now and then a sandstorm hides everything farther than an arm's length. Drawn in
code (no image files needed)."""

from __future__ import annotations

import math
import random

import pygame

from jojo_arena.combat.arena import Arena, Obstacle
from jojo_arena.engine.effects import blit_glow, radial_glow
from jojo_arena.stages.base import StageDef
from jojo_arena.stages.cairo_night import HOLE, OUTLINE, CairoNightRenderer, _to_pygame

ROTOR = (70, 74, 86)
HULL = (214, 214, 206)
HULL_DARK = (156, 156, 150)
STRIPE = (60, 110, 170)
BUGGY = (168, 64, 44)
BUGGY_DARK = (112, 40, 30)
ROCK = (150, 116, 84)
ROCK_DARK = (112, 84, 60)
ROCK_LIGHT = (186, 152, 112)
CANTEEN = (92, 110, 70)
CAP = (200, 200, 196)
WATER = (86, 120, 156)
WATER_SHEEN = (176, 206, 230)


class DesertRenderer(CairoNightRenderer):
    def __init__(self, stage: StageDef, size: tuple[int, int] = (480, 270)) -> None:
        super().__init__(stage, size)
        self._storm_layer = pygame.Surface(size, pygame.SRCALPHA)

    # Static layers --------------------------------------------------------------------

    def _draw_cobbles(self, surface: pygame.Surface) -> None:
        """The sand: wind ripples in long wavy lines, a few darker grains."""
        pal = self.palette
        surface.fill(pal["sand"])
        rng = random.Random(21)
        for y in range(4, self.size[1], 7):
            phase = rng.uniform(0, math.tau)
            for x in range(0, self.size[0]):
                wave = round(math.sin(x * 0.09 + phase) * 1.5)
                if (x + y) % 3:
                    surface.set_at((x, y + wave), pal["sand_light"])
                if (x + y) % 5 == 0:
                    surface.set_at((x, y + wave + 1), pal["sand_dark"])
        for _ in range(500):
            x, y = rng.randrange(self.size[0]), rng.randrange(self.size[1])
            surface.set_at((x, y), pal["sand_dark"] if rng.random() < 0.6 else pal["sand_light"])

    def _draw_markings(self, surface: pygame.Surface) -> None:
        """The soft dunes and the sinking sand where the buggy went down."""
        for floor in self.stage.surfaces:
            if floor.rect is None:
                continue
            rect = _to_pygame(floor.rect)
            color = self.palette.get(floor.look, self.palette["dune"])
            pygame.draw.ellipse(surface, color, rect)
            ring = rect.inflate(-10, -8)
            pygame.draw.ellipse(surface, self.palette["sand_dark"], ring, 1)
            if floor.look == "sinking":
                # Wet sand, sucked down in rings round where the car sank.
                for k in range(3):
                    inner = rect.inflate(-14 - k * 10, -10 - k * 8)
                    if inner.w > 4 and inner.h > 4:
                        pygame.draw.ellipse(surface, self.palette["sand_dark"], inner, 1)
        self._draw_water_hole(surface)

    def _draw_water_hole(self, surface: pygame.Surface) -> None:
        """The rare water hole: a small pool in a ring of wet sand and stones."""
        for lurker in self.stage.lurkers:
            center = (round(lurker.spot.x), round(lurker.spot.y))
            wet = pygame.Rect(0, 0, 38, 20)
            wet.center = center
            pygame.draw.ellipse(surface, self.palette["sinking"], wet)
            pool = wet.inflate(-10, -7)
            pygame.draw.ellipse(surface, OUTLINE, pool.inflate(2, 2))
            pygame.draw.ellipse(surface, WATER, pool)
            surface.fill(WATER_SHEEN, (pool.x + 5, pool.y + 2, pool.w // 3, 1))
            for dx, dy in ((-19, -2), (17, 1), (-12, 8), (11, -7)):  # stones round it
                stone = pygame.Rect(center[0] + dx - 2, center[1] + dy - 1, 5, 3)
                pygame.draw.ellipse(surface, OUTLINE, stone.inflate(2, 2))
                pygame.draw.ellipse(surface, ROCK, stone)

    def _build_frame(self) -> pygame.Surface:
        """Beyond the edge: the sky's heat at the top, dunes to the horizon, the hill
        N'Doul listens from (a speck on its top), and more dunes below."""
        pal = self.palette
        rng = random.Random(33)
        frame = pygame.Surface(self.size)
        frame.fill(pal["far_dune"])
        horizon = 42  # below the HUD's bars, so the hill shows
        frame.fill(pal["sky"], (0, 0, self.size[0], horizon))
        for x in range(0, self.size[0], 2):  # the horizon line of dunes
            height = 5 + round(3 * math.sin(x * 0.03) + 2 * math.sin(x * 0.11))
            frame.fill(pal["far_dune"], (x, horizon - height, 2, height))
        # The hill, and N'Doul on it under his drape, nearly four kilometres away.
        hill = [(272, horizon + 2), (304, 31), (326, 30), (362, horizon + 2)]
        pygame.draw.polygon(frame, pal["hill"], hill)
        frame.fill((60, 44, 40), (314, 27, 2, 3))
        frame.fill((240, 236, 226), (313, 25, 4, 3))
        for y in range(horizon + 6, self.size[1], 6):
            for x in range(rng.randrange(8), self.size[0], rng.randint(14, 30)):
                frame.fill(pal["sand_dark"], (x, y, rng.randint(4, 10), 1))
        frame.set_colorkey(HOLE)
        bounds = self.stage.bounds
        pygame.draw.rect(frame, HOLE, _to_pygame(bounds.rect), border_radius=int(bounds.radius))
        return frame

    def _draw_curb(self, surface: pygame.Surface) -> None:
        """No wall: the arena ends where the sand rises into a dune."""
        bounds = self.stage.bounds
        rect = _to_pygame(bounds.rect)
        radius = int(bounds.radius)
        pygame.draw.rect(
            surface, self.palette["dune"], rect.inflate(8, 8), 4, border_radius=radius + 4
        )
        pygame.draw.rect(
            surface, self.palette["sand_dark"], rect.inflate(2, 2), 1, border_radius=radius + 1
        )

    # Per-frame drawing ----------------------------------------------------------------

    def draw_lights(self, surface: pygame.Surface, tick: int) -> None:
        """No lamps under this sun: the mirages tremble at the edge instead."""
        haze = self.palette["haze"]
        for i, x in enumerate((70, 170, 230, 410)):
            sway = math.sin(tick * 0.05 + i * 2.1)
            y = 40 + round(2 * sway)
            width = 26 + round(6 * math.sin(tick * 0.03 + i))
            for k in range(3):
                surface.fill(haze, (x - width // 2 + k * 3, y + k * 2, width - k * 6, 1))

    def draw_weather(self, surface: pygame.Surface, match, tick: int) -> None:
        """The sandstorm: a veil of sand over everything, thick streaks blowing across,
        and only a little clear air round each fighter."""
        for weather in match.arena.weather:
            if weather.look != "sandstorm":
                continue
            strength = weather.strength(tick)
            if strength <= 0:
                continue
            layer = self._storm_layer
            storm = self.palette["storm"]
            layer.fill((*storm, round(215 * strength)))
            for fighter in match.fighters:
                center = (round(fighter.pos.x), round(fighter.pos.y) - 16)
                for radius, alpha in ((46, 120), (34, 60), (24, 0)):
                    pygame.draw.circle(layer, (*storm, round(alpha * strength)), center, radius)
            rng = random.Random(tick // 2)
            for _ in range(70):
                y = rng.randrange(self.size[1])
                x = (rng.randrange(self.size[0]) + tick * 6) % (self.size[0] + 40) - 20
                length = rng.randint(10, 34)
                color = (*self.palette["sand_light"], round(170 * strength))
                pygame.draw.line(layer, color, (x, y), (x + length, y + 2), 1)
            surface.blit(layer, (0, 0))

    def draw_obstacle(self, surface: pygame.Surface, obstacle: Obstacle) -> None:
        if obstacle.broken:
            return
        shake = (1 if obstacle.flash % 2 else -1) if obstacle.flash else 0
        rect = _to_pygame(obstacle.rect).move(shake, 0)
        damaged = obstacle.hp < obstacle.max_hp / 2
        if obstacle.kind == "helicopter":
            self._draw_helicopter(surface, rect, damaged)
        elif obstacle.kind == "buggy":
            self._draw_buggy(surface, rect)
        elif obstacle.kind == "canteen":
            self._draw_canteen(surface, rect)
        else:
            self._draw_rock(surface, rect, damaged)

    def _draw_helicopter(self, surface: pygame.Surface, rect: pygame.Rect, damaged: bool):
        """The Foundation's helicopter on its side: the cabin, the tail boom snapped off at
        an angle, a bent rotor blade, smoke."""
        cabin = pygame.Rect(rect.x, rect.y + 4, rect.w * 5 // 9, rect.h - 6)
        pygame.draw.ellipse(surface, OUTLINE, cabin.inflate(2, 2))
        pygame.draw.ellipse(surface, HULL, cabin)
        surface.fill(HULL_DARK, (cabin.x + 4, cabin.bottom - 6, cabin.w - 8, 4))
        surface.fill(STRIPE, (cabin.x + 6, cabin.centery - 1, cabin.w - 12, 3))
        surface.fill((70, 110, 140), (cabin.x + 4, cabin.y + 4, 9, 6))  # the cockpit glass
        tail_a = (cabin.right - 2, cabin.centery)
        tail_b = (rect.right - 2, rect.y + 2)
        pygame.draw.line(surface, OUTLINE, tail_a, tail_b, 5)
        pygame.draw.line(surface, HULL_DARK, tail_a, tail_b, 3)
        pygame.draw.line(
            surface, OUTLINE, (cabin.centerx - 18, rect.y), (cabin.centerx + 20, rect.y + 7), 3
        )
        pygame.draw.line(
            surface, ROTOR, (cabin.centerx - 18, rect.y), (cabin.centerx + 20, rect.y + 7), 1
        )
        if damaged:
            surface.fill(OUTLINE, (cabin.x + cabin.w // 2, cabin.y + 3, 6, 4))
        tick = pygame.time.get_ticks() // 120
        for k in range(3):
            puff = (cabin.centerx - 4 + k * 3, cabin.y - 4 - ((tick + k * 3) % 9))
            pygame.draw.circle(surface, (120, 112, 104), puff, 3)

    def _draw_buggy(self, surface: pygame.Surface, rect: pygame.Rect):
        """The group's buggy, sunk to its doors in the sand Geb soaked."""
        body = rect.inflate(-2, -6).move(0, -2)
        pygame.draw.rect(surface, OUTLINE, body.inflate(2, 2), border_radius=3)
        pygame.draw.rect(surface, BUGGY, body, border_radius=3)
        surface.fill(BUGGY_DARK, (body.x + 2, body.y + 2, body.w - 4, 3))
        surface.fill((70, 100, 120), (body.x + 5, body.y + 5, body.w - 10, 3))
        sand = pygame.Rect(rect.x - 3, rect.bottom - 7, rect.w + 6, 7)
        pygame.draw.ellipse(surface, self.palette["sinking"], sand)
        pygame.draw.ellipse(surface, self.palette["sand_dark"], sand, 1)

    def _draw_rock(self, surface: pygame.Surface, rect: pygame.Rect, damaged: bool):
        points = [
            (rect.x + 2, rect.bottom),
            (rect.x, rect.y + rect.h // 2),
            (rect.x + rect.w // 3, rect.y),
            (rect.right - 4, rect.y + 2),
            (rect.right, rect.bottom),
        ]
        pygame.draw.polygon(surface, OUTLINE, points)
        inner = [(x + (1 if x < rect.centerx else -1), y + 1) for x, y in points]
        pygame.draw.polygon(surface, ROCK, inner)
        surface.fill(ROCK_LIGHT, (rect.x + rect.w // 3, rect.y + 2, rect.w // 3, 2))
        surface.fill(ROCK_DARK, (rect.x + 2, rect.bottom - 3, rect.w - 4, 2))
        if damaged:
            pygame.draw.line(surface, OUTLINE, rect.midtop, rect.center, 1)

    def _draw_canteen(self, surface: pygame.Surface, rect: pygame.Rect):
        """The canteen Geb hid in, lying in the sand."""
        pygame.draw.ellipse(surface, OUTLINE, rect.inflate(2, 2))
        pygame.draw.ellipse(surface, CANTEEN, rect)
        surface.fill(CAP, (rect.centerx - 1, rect.y - 1, 2, 2))
        blit_glow(surface, radial_glow(3, (40, 60, 80)), rect.center)

    def draw_floor_details(self, surface: pygame.Surface, arena: Arena) -> None:
        for obstacle in arena.obstacles:
            if obstacle.broken:
                rect = _to_pygame(obstacle.rect)
                rng = random.Random(rect.x * 7 + rect.y)
                for _ in range(6):
                    x = rng.randint(rect.x, rect.right)
                    y = rng.randint(rect.y, rect.bottom)
                    surface.fill(OUTLINE, (x - 1, y - 1, 4, 3))
                    surface.fill(ROCK_DARK, (x, y, 2, 1))
