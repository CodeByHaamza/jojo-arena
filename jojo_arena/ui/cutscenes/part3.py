"""The cutscenes of the Stardust Crusaders and of DIO's road roller."""

from __future__ import annotations

import math
import random

import pygame

from jojo_arena.combat.traps import web_layout
from jojo_arena.engine.effects import blit_glow, blit_shadow, radial_glow
from jojo_arena.engine.geometry import Vec2
from jojo_arena.ui import sfx, text, vfx
from jojo_arena.ui.cutscenes.base import OUTLINE, CutscenePlayer


def draw_road_roller(surface: pygame.Surface, foot: Vec2, face_right: bool, crack: float):
    """A road roller seen from the side, bottom centre at `foot`: the steel drum in front
    under its striped fender, the big rear wheel under the engine, the driver's seat and
    wheel between them, the exhaust stack. Generic heavy machinery in the game's style:
    dark outline, three tones, a highlight. `crack`: 0 to 1, how battered it is."""
    x, y = round(foot.x), round(foot.y)
    d = 1 if face_right else -1
    yellow, yellow_dark, yellow_light = (232, 184, 58), (172, 122, 30), (255, 226, 120)
    steel, steel_dark, steel_light = (138, 140, 152), (84, 86, 100), (196, 198, 210)
    rubber, seat = (40, 38, 46), (52, 44, 54)

    def span(a: int, b: int, top: int, bottom: int) -> pygame.Rect:
        left, right = sorted((x + d * a, x + d * b))
        return pygame.Rect(left, y + top, right - left, bottom - top)

    # The exhaust stack, behind everything.
    stack = span(-27, -24, -44, -28)
    surface.fill(OUTLINE, stack.inflate(2, 2))
    surface.fill(steel_dark, stack)
    surface.fill(OUTLINE, (stack.x - 1, stack.y - 2, stack.w + 2, 2))
    # The engine body, rounded at the back, and the rear wheel under it.
    body = span(-33, 6, -31, -14)
    pygame.draw.rect(surface, OUTLINE, body.inflate(2, 2), border_radius=5)
    pygame.draw.rect(surface, yellow, body, border_radius=4)
    surface.fill(yellow_dark, (body.x + 1, body.bottom - 5, body.w - 2, 5))
    surface.fill(yellow_light, (body.x + 3, body.y + 1, body.w - 6, 2))
    grille = span(-31, -26, -27, -18)
    surface.fill(OUTLINE, grille)
    for gx in range(grille.x + 1, grille.right, 2):
        surface.fill(steel_dark, (gx, grille.y + 1, 1, grille.h - 2))
    wheel = (x - d * 19, y - 11)
    pygame.draw.circle(surface, OUTLINE, wheel, 12)
    pygame.draw.circle(surface, rubber, wheel, 11)
    for k in range(8):  # the tread
        angle = math.tau * k / 8
        tread = (round(wheel[0] + math.cos(angle) * 10), round(wheel[1] + math.sin(angle) * 10))
        surface.fill(OUTLINE, (tread[0], tread[1], 2, 2))
    pygame.draw.circle(surface, steel_dark, wheel, 6)
    pygame.draw.circle(surface, steel, wheel, 4)
    surface.set_at((wheel[0] - 1, wheel[1] - 1), steel_light)
    fender = span(-31, -7, -25, -22)  # over the rear wheel
    surface.fill(OUTLINE, fender.inflate(2, 2))
    surface.fill(yellow_dark, fender)
    # The driver's seat and the steering wheel on its column.
    back = span(-14, -10, -42, -31)
    surface.fill(OUTLINE, back.inflate(2, 2))
    surface.fill(seat, back)
    cushion = span(-14, -5, -34, -31)
    surface.fill(OUTLINE, cushion.inflate(2, 2))
    surface.fill(seat, cushion)
    pygame.draw.line(surface, OUTLINE, (x + d * 2, y - 31), (x + d * -1, y - 39), 2)
    pygame.draw.ellipse(surface, OUTLINE, span(-5, 3, -42, -38))
    # The front drum: a steel cylinder seen end on, its hub, its rim.
    drum = (x + d * 19, y - 13)
    pygame.draw.circle(surface, OUTLINE, drum, 14)
    pygame.draw.circle(surface, steel_dark, drum, 13)
    pygame.draw.circle(surface, steel, (drum[0] - 1, drum[1] - 1), 11)
    pygame.draw.circle(surface, steel_dark, drum, 8, 1)
    pygame.draw.circle(surface, OUTLINE, drum, 4)
    pygame.draw.circle(surface, steel_light, drum, 2)
    pygame.draw.arc(surface, steel_light, (drum[0] - 11, drum[1] - 11, 20, 20), 1.7, 2.9, 2)
    # Its yoke: the fork arm down to the axle, and the striped fender over it.
    arm = [
        (x + d * 14, y - 27),
        (x + d * 24, y - 27),
        (x + d * 21, y - 13),
        (x + d * 17, y - 13),
    ]
    pygame.draw.polygon(surface, OUTLINE, [(px - 1, py) for px, py in arm])
    pygame.draw.polygon(surface, OUTLINE, [(px + 1, py) for px, py in arm])
    pygame.draw.polygon(surface, yellow_dark, arm)
    pygame.draw.line(surface, yellow, (x + d * 16, y - 26), (x + d * 18, y - 15), 1)
    pygame.draw.circle(surface, OUTLINE, drum, 4)
    pygame.draw.circle(surface, steel_light, drum, 2)
    top = span(4, 34, -33, -27)
    surface.fill(OUTLINE, top.inflate(2, 2))
    surface.fill(yellow, top)
    surface.fill(yellow_light, (top.x + 1, top.y, top.w - 2, 1))
    clip = surface.get_clip()
    surface.set_clip(top.clip(clip))
    for k in range(top.x - 6, top.right, 6):  # hazard stripes
        pygame.draw.line(surface, OUTLINE, (k, top.bottom - 1), (k + 4, top.y + 1), 2)
    surface.set_clip(clip)
    if crack > 0:
        rng = random.Random(7)
        for _ in range(round(crack * 12)):
            area = rng.choice((body, top))
            sx = rng.randint(area.left + 2, max(area.left + 2, area.right - 3))
            sy = rng.randint(area.top + 1, max(area.top + 1, area.bottom - 2))
            ex, ey = sx + rng.randint(-7, 7), sy + rng.randint(-4, 4)
            ex = min(max(ex, area.left + 1), area.right - 2)  # the crack stays on the metal
            ey = min(max(ey, area.top + 1), area.bottom - 2)
            pygame.draw.line(surface, OUTLINE, (sx, sy), (ex, ey), 1)
        for _ in range(round(crack * 4)):  # dents in the drum
            dx, dy = rng.randint(-8, 8), rng.randint(-8, 8)
            pygame.draw.circle(surface, steel_dark, (drum[0] + dx, drum[1] + dy), 2)


class RoadRoller(CutscenePlayer):
    length = 330
    AFTERSHOCKS = (298, 305, 314)
    ROAD = (104, 98, 96)
    WRECK = ((232, 184, 58), (172, 122, 30), (138, 140, 152), (84, 86, 100), (40, 38, 46))

    def camera(self, f):
        v = self.v
        if f < 22:
            return (self.u + v) * 0.5, 2
        if f < 70:
            return Vec2(240, 140), 1
        if f < 108:
            return v + Vec2(0, -20), 2
        if f < 160:
            return Vec2(v.x, v.y - 50), 1
        if f < 262:
            return v + Vec2(0, -24), 2
        if f < 292:
            return Vec2(240, 140), 1
        return v + Vec2(0, -20), 2

    def negative(self, f):
        return 34 <= f < 262

    def cue(self, f):
        v, u, words, fx = self.v, self.u, self.world_words, self.fx
        hit = self.chest(self.scene.target, v)
        if f == 1:
            words.add(sfx.DON, self.head(self.scene.target, v), "impact", 2, 30, 0.3, 1)
            fx.add(vfx.Flash(hit, 18))
            fx.focus(hit, heavy=True)
            self.shake = 10
        if f == 24:
            self.shout("ZA WARUDO !")
        if 30 <= f <= 56 and f % 6 == 0:
            fx.add(vfx.Ring(self.chest(self.scene.user, u), (255, 236, 160), 7.0, 40, 2))
        if f == 40:
            self.words.add(sfx.DODODO, Vec2(120, 220), "menace", 2, 40, 0.3, 1)
        if f == 72:
            self.shout("WRYYYYY !", (240, 60))
        if 72 <= f < 100 and f % 3 == 0:
            fx.add(vfx.SpeedLines(self.chest(self.scene.user, u, lift=(f - 70) * 7), Vec2(0, -1)))
        if f == 110:
            self.shout("ROAD ROLLER DA !", (240, 60), 3, 60)
        if f == 160:
            words.add(sfx.DOGO, v + Vec2(0, -40), "impact", 3, 40, 0.3, 2)
            fx.dust(v, 16, 2.4, 5)
            fx.add(vfx.Ring(v + Vec2(0, -10), (255, 230, 170), 4.0, 18, 3))
            # The road breaks under it: slabs of it thrown out (no fire yet).
            for i in range(12):
                push = Vec2.from_angle(6.283 * i / 12 + self.rng.uniform(-0.2, 0.2), 1.8)
                rise = self.rng.uniform(1.5, 3.5)
                fx.add(vfx.Debris(v, Vec2(push.x, push.y * 0.5), rise, 3, self.ROAD, 70))
            self.flash, self.shake = 6, 16
        if f == 180:
            self.words.add(sfx.DODODO, Vec2(360, 220), "menace", 2, 60, 0.2, 1)
        if 178 <= f < 262 and f % 4 == 0:
            style = sfx.shout_style(self.aura(self.scene.user))
            spot = Vec2(240 + self.rng.uniform(-150, 150), self.rng.uniform(60, 210))
            self.words.add("MUDA", spot, style, self.rng.choice((2, 2, 3)), 22, 0.6, 1)
            self.shake = max(self.shake, 3)
        if f == 262:
            self.flash = 8
        if f == 266:
            self.caption("... ET LE TEMPS REPREND SON COURS")
        if f == 292:
            # Time moves again and the road roller blows up, in pieces of itself.
            center = v + Vec2(0, -14)
            for speed, life in ((3.0, 24), (5.0, 30), (7.5, 36)):
                fx.add(vfx.Ring(center, (255, 200, 120), speed, life, 3))
            fx.explosion(center, 56, ground=v, debris=self.WRECK, pieces=22)
            fx.dust(v, 24, 3.2, 6, (120, 100, 90), 30)
            words.add(sfx.BAAN, center + Vec2(0, -20), "ko", 4, 40, 0.2, 2)
            self.flash, self.shake = 10, 24
        if f in self.AFTERSHOCKS:
            # The fuel tank, then the engine: smaller blasts around the first one.
            spot = v + Vec2(self.rng.uniform(-26, 26), self.rng.uniform(-24, -4))
            fx.explosion(spot, self.rng.uniform(20, 30), ground=v, debris=self.WRECK, pieces=6)
            words.add(sfx.BOOM, spot + Vec2(0, -12), "impact", 2, 26, 0.4, 1)
            self.shake = max(self.shake, 10)
        if f > 292 and f % 3 == 0:
            fx.smoke_column(v + Vec2(0, -10), 30)

    def roller_height(self, f: int) -> float:
        t = min(1.0, max(0.0, (f - 108) / 52))
        return 320 * (1 - t) ** 2

    def scene_draw(self, world, f):
        u, v = self.u, self.v
        dio = self.scene.user
        right = self.side > 0
        if f < 70:
            # The opening blow, then the time stop pose.
            anim, frame = ("light", 2) if f < 22 else ("pose", f // 20)
            self.victim(world, f)
            self.body(world, dio, u, anim, frame, right)
            stand_at = u + Vec2(self.side * 13, -6) if f < 22 else u + Vec2(-self.side * 10, -8)
            self.body(world, dio, stand_at, anim, frame, right, stand=True, alpha=220)
            return
        if f < 108:
            self.victim(world, f)
            lift = (f - 70) * 7
            self.body(world, dio, u, "leap", 1, right, lift=lift, shadow=lift < 40)
            return
        if f < 292:
            height = self.roller_height(f)
            self.victim(world, f)
            if f < 160:
                # Its shadow grows on the frozen victim as the road roller falls.
                size = round(14 + 30 * (1 - height / 320))
                blit_shadow(world, (v.x, v.y), size * 2, max(4, size // 2))
            jitter = Vec2(self.rng.randint(-1, 1), 0) if f >= 178 else Vec2()
            foot = v + jitter + Vec2(0, -height)
            crack = max(0.0, (f - 178) / 84) if f >= 178 else 0.0
            draw_road_roller(world, foot, right, crack)
            top = foot + Vec2(self.side * 18, -33)  # on the fender over the drum
            if f < 262:
                punch = 1 + (f // 3) % 2 if f >= 178 else 0
                anim = "light" if f >= 178 else "idle"
                self.body(world, dio, top, anim, punch, right, shadow=False)
                if f >= 178:
                    stand_at = top + Vec2(-self.side * 8, -10)
                    self.body(world, dio, stand_at, "light", punch, right, stand=True, alpha=220)
                    chest = self.chest(dio, stand_at, stand=True)
                    aura = self.aura(dio)
                    vfx.draw_flurry(world, chest, Vec2(self.side * 0.3, 1), aura, f * 13, 30, 14)
            else:
                # Time moves again: DIO springs off the road roller.
                t = (f - 262) / 30
                spot = top + (u - top) * t
                lift = math.sin(math.pi * t) * 30
                self.body(world, dio, spot, "leap", 2, right, lift=lift, shadow=False)
            return
        self.victim(world, f)
        self.body(world, dio, u, "pose", 0, right)


class StarFinish(CutscenePlayer):
    length = 276

    def camera(self, f):
        v, side = self.v, self.side
        if f < 20:
            return (self.u + v) * 0.5, 2
        if f < 60:
            return Vec2(240, 140), 1
        if 200 <= f < 214:
            return v + Vec2(0, -16), 3
        if f < 224:
            return v - Vec2(side * 18, 20), 2
        if f < 250:
            return Vec2(240, 140), 1
        return v + Vec2(0, -16), 2

    def negative(self, f):
        return 30 <= f < 224

    def cue(self, f):
        v, fx = self.v, self.fx
        hit = self.chest(self.scene.target, v)
        user = self.scene.user
        if f == 1:
            self.world_words.add(sfx.DON, self.head(self.scene.target, v), "impact", 2, 30)
            fx.add(vfx.Flash(hit, 18))
            fx.focus(hit, heavy=True)
            self.shake = 10
        if f == 22:
            self.shout("STAR PLATINUM : THE WORLD !", (240, 52), 2, 60)
        if 30 <= f <= 50 and f % 6 == 0:
            fx.add(vfx.Ring(self.chest(user, self.u), (200, 180, 255), 7.0, 40, 2))
        if 60 <= f < 196:
            if f % 4 == 0:
                style = sfx.shout_style(self.aura(user))
                spot = Vec2(240 + self.rng.uniform(-170, 170), self.rng.uniform(50, 220))
                self.words.add("ORA", spot, style, self.rng.choice((2, 2, 3)), 22, 0.6, 1)
            if f % 8 == 0:
                fx.focus(hit, heavy=True)
                fx.add(vfx.Flash(hit, 10))
            self.shake = max(self.shake, 2)
        if f == 196:
            self.shout("ORAAAAA !", (240, 60), 4, 50)
        if f == 200:
            fx.add(vfx.Flash(hit, 30))
            fx.add(vfx.Ring(hit, (255, 255, 255), 4.0, 20, 3))
            self.world_words.add(sfx.DOGO, hit + Vec2(0, -14), "impact", 3, 50, 0.2, 2)
            self.flash, self.shake = 8, 16
        if f == 224:
            self.flash = 8
        if f == 228:
            self.caption("... ET LE TEMPS REPREND SON COURS")
        if f == 252:
            fx.add(vfx.Ring(hit, (255, 230, 170), 5.0, 22, 3))
            fx.dust(v, 14, 2.4, 5)
            self.shake = 14

    def scene_draw(self, world, f):
        u, v, side = self.u, self.v, self.side
        jotaro = self.scene.user
        right = side > 0
        self.victim(world, f)
        if f < 20:
            self.body(world, jotaro, u, "light", 2, right)
            self.body(world, jotaro, u + Vec2(side * 13, -6), "light", 2, right, stand=True)
            return
        if f < 60:
            self.body(world, jotaro, u, "pose", f // 20, right)
            stand_at = u + Vec2(-side * 10, -8)
            self.body(world, jotaro, stand_at, "pose", f // 20, right, stand=True, alpha=220)
            return
        self.body(world, jotaro, v - Vec2(side * 44, 0), "pose", 0, right)
        stand_at = v - Vec2(side * 20, 0) + Vec2(0, -6)
        if f < 196:
            punch = 1 + (f // 2) % 2
            self.body(world, jotaro, stand_at, "light", punch, right, stand=True)
            chest = self.chest(jotaro, stand_at, stand=True)
            aura = self.aura(jotaro)
            vfx.draw_flurry(world, chest, Vec2(side, 0), aura, f * 17, 30, 18, size=1)
            vfx.draw_flurry(world, chest + Vec2(0, 6), Vec2(side, 0), aura, f * 19, 26, 10)
        else:
            self.body(world, jotaro, stand_at, "uppercut", 2, right, stand=True)


class ChariotClones(CutscenePlayer):
    length = 240
    CLONES = 6

    def camera(self, f):
        if f < 20:
            return (self.u + self.v) * 0.5, 2
        if f < 56:
            return self.u + Vec2(0, -16), 2
        return self.v + Vec2(0, -16), 2

    def cue(self, f):
        v, fx, user = self.v, self.fx, self.scene.user
        hit = self.chest(self.scene.target, v)
        if f == 1:
            self.world_words.add(sfx.DON, self.head(self.scene.target, v), "impact", 2, 30)
            fx.add(vfx.Flash(hit, 16))
            fx.focus(hit, heavy=True)
            self.shake = 8
        if f == 22:
            self.shout("ARMOR OFF !", (240, 56), 3, 50)
            chest = self.chest(user, self.u + Vec2(-self.side * 10, -8), stand=True)
            fx.dust(chest, 14, 2.6, 2, (196, 200, 214), 26)  # shards of armor
            fx.add(vfx.Flash(chest, 24))
        if 56 <= f < 190 and f % 3 == 0:
            fx.add(vfx.Flash(hit, 9))
            if f % 6 == 0:
                style = sfx.shout_style(self.aura(user))
                spot = Vec2(240 + self.rng.uniform(-160, 160), self.rng.uniform(50, 220))
                self.words.add("ORA", spot, style, self.rng.choice((2, 2, 3)), 22, 0.6, 1)
            self.shake = max(self.shake, 2)
        if f == 190:
            self.shout("ORA ORA ORA !", (240, 60), 4, 40)
        if f == 196:
            fx.add(vfx.Flash(hit, 34))
            fx.add(vfx.Ring(hit, (230, 236, 255), 4.0, 22, 3))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.DOGO, hit + Vec2(0, -14), "impact", 3, 44, 0.2, 2)
            self.flash, self.shake = 8, 16

    def clone_spots(self, f: int) -> list[Vec2]:
        """The afterimages stand in a ring around the victim, turning slowly."""
        spin = f * 0.02
        spots = []
        for i in range(self.CLONES):
            angle = spin + i * math.tau / self.CLONES
            spots.append(self.v + Vec2(math.cos(angle) * 34, math.sin(angle) * 18))
        return spots

    def scene_draw(self, world, f):
        u, v, side = self.u, self.v, self.side
        pol = self.scene.user
        right = side > 0
        hit = self.chest(self.scene.target, v)
        if f < 56:
            self.victim(world, f)
            self.body(world, pol, u, "light" if f < 20 else "pose", 1, right)
            stand_at = u + Vec2(side * 13, -6) if f < 20 else u + Vec2(-side * 10, -8)
            self.body(world, pol, stand_at, "light", 2 if f < 20 else 0, right, stand=True)
            if f < 20:
                tip = hit
                start = self.chest(pol, stand_at, stand=True)
                vfx.draw_reach(world, start, tip, self.aura(pol), "blade", 2)
            return
        spots = self.clone_spots(f)
        behind = [s for s in spots if s.y < v.y]
        front = [s for s in spots if s.y >= v.y]
        fading = f >= 215
        alpha = 150 if not fading else max(0, round(150 * (240 - f) / 25))
        all_strike = 190 <= f < 215
        for group, victim_next in ((behind, True), (front, False)):
            for spot in group:
                facing = v.x >= spot.x
                striking = all_strike or (f // 3) % self.CLONES == spots.index(spot)
                anim, frame = ("light", 2) if striking else ("idle", 0)
                self.body(world, pol, spot, anim, frame, facing, stand=True, alpha=alpha)
                if striking and not fading:
                    start = self.chest(pol, spot, stand=True)
                    vfx.draw_reach(world, start, hit, self.aura(pol), "blade", 2)
            if victim_next:
                self.victim(world, f)


class HierophantWeb(CutscenePlayer):
    length = 156

    def __init__(self, view, match, scene):
        super().__init__(view, match, scene)
        self.nodes, self.edges = web_layout(match.arena.bounds.rect, scene.move.web)
        columns = scene.move.web.columns
        # Hierophant runs the rows in a snake, anchoring a thread at every point.
        order = []
        for row in range(scene.move.web.rows):
            cols = range(columns) if row % 2 == 0 else range(columns - 1, -1, -1)
            order += [row * columns + c for c in cols]
        self.path = order

    def camera(self, f):
        if f < 24:
            return self.u + Vec2(0, -16), 2
        return Vec2(240, 140), 1

    def progress(self, f: int) -> float:
        """How far along its path Hierophant is: 0 at the first anchor, 1 at the last."""
        return min(1.0, max(0.0, (f - 24) / 96))

    def visited(self, f: int) -> int:
        return 1 + int(self.progress(f) * (len(self.path) - 1))

    def cue(self, f):
        user, fx = self.scene.user, self.fx
        if f == 2:
            aura = self.aura(user)
            fx.add(vfx.Ring(self.chest(user, self.u), aura, 3.0, 20, 2))
            self.words.add("HIEROPHANT GREEN !", Vec2(240, 56), sfx.shout_style(aura), 2, 40)
        if f in (6, 14):
            self.world_words.menace(self.chest(user, self.u), 1 if f == 6 else -1)
        if 24 <= f < 120 and f % 5 == 0:
            spot = self.hierophant_spot(f)
            fx.add(vfx.Flash(spot + Vec2(0, -10), 8, self.aura(user), 8))
        if f == 122:
            self.shout("EMERALD SPLASH : 20 METRES !", (240, 56), 2, 40)
            self.flash = 4

    def hierophant_spot(self, f: int) -> Vec2:
        path = [self.nodes[i] for i in self.path]
        t = self.progress(f) * (len(path) - 1)
        i = min(len(path) - 2, int(t))
        return path[i] + (path[i + 1] - path[i]) * (t - i)

    def scene_draw(self, world, f):
        user = self.scene.user
        aura = self.aura(user)
        right = self.side > 0
        visited = set(self.path[: self.visited(f)]) if f >= 24 else set()
        for a, b in self.edges:
            if a in visited and b in visited:
                vfx.draw_thread(world, self.nodes[a], self.nodes[b], aura, f)
        for i in visited:
            vfx.draw_projectile(world, "gem", self.nodes[i] + Vec2(0, -2), Vec2(0, -1), 3, aura)
        self.victim(world, f)
        self.body(world, user, self.u, "pose", f // 20, right)
        if f < 24:
            stand_at = self.u + Vec2(-self.side * 10, -8)
            self.body(world, user, stand_at, "pose", 0, right, stand=True, alpha=220)
        elif f < 120:
            spot = self.hierophant_spot(f)
            last = self.nodes[self.path[self.visited(f) - 1]]
            vfx.draw_thread(world, last, spot, aura, f)
            self.body(world, user, spot, "dash", 0, spot.x >= last.x, stand=True, alpha=220)


class HierophantInside(CutscenePlayer):
    """Hierophant unravels into a ribbon, slips into the victim's mouth, and the victim
    convulses until the emeralds burst out of them."""

    length = 144

    def camera(self, f):
        if f < 18:
            return (self.u + self.v) * 0.5, 2
        if f < 110:
            return self.v + Vec2(0, -18), 3 if 60 <= f < 70 else 2
        return self.v + Vec2(0, -24), 2

    def cue(self, f):
        v, fx, user = self.v, self.fx, self.scene.user
        aura = self.aura(user)
        hit = self.chest(self.scene.target, v)
        mouth = self.head(self.scene.target, v) + Vec2(0, 8)
        if f == 1:
            fx.add(vfx.Flash(hit, 14, aura))
            fx.focus(hit, heavy=False)
            self.shake = 6
        if f == 22:
            self.world_words.menace(hit, 1)
        if f == 50:
            self.shout(text.PUNISHMENT_TIME, (240, 56), 2, 50)
        if 56 <= f < 110 and f % 18 == 0:
            spot = mouth + Vec2(self.rng.uniform(-8, 8), -10)
            style = sfx.shout_style(aura)
            self.world_words.add(sfx.HEARTBEAT, spot, style, 2, 20, 0.3, 2)
            fx.add(vfx.Flash(hit, 16, aura, 8))
            self.shake = 5
        if f == 110:
            fx.add(vfx.Flash(hit, 40, (180, 255, 200), 14))
            for speed, life in ((2.5, 18), (4.0, 24)):
                fx.add(vfx.Ring(hit, aura, speed, life, 3))
            self.world_words.add(sfx.BAAN, mouth + Vec2(0, -14), "impact", 3, 40, 0.3, 2)
            self.flash, self.shake = 8, 16

    def scene_draw(self, world, f):
        u, v, side = self.u, self.v, self.side
        user, target = self.scene.user, self.scene.target
        right = side > 0
        aura = self.aura(user)
        mouth = self.head(target, v) + Vec2(0, 8)
        self.body(world, user, u, "special" if f < 50 else "pose", 1, right)
        hg_spot = u + Vec2(side * 18, -8)
        lift = 0.0
        if f < 110:
            jolt = Vec2(self.rng.randint(-2, 2), self.rng.randint(-1, 1)) if f >= 56 else Vec2()
            self.body(world, target, v + jolt, "hurt", (f // 5) % 2, not right)
        else:
            lift = min(30.0, (f - 110) * 2.5)
            self.body(world, target, v, "hurt", 1, not right, lift=lift)
        if f < 18:
            # The tentacles have caught the victim from above.
            self.body(world, user, hg_spot, "special", 2, right, stand=True, alpha=220)
            start = self.chest(user, hg_spot, stand=True)
            for bend in (-10, 0, 10):
                high = (start + mouth) * 0.5 + Vec2(bend, -24)
                vfx.draw_reach(world, start, high, aura, "tentacle", 1)
                vfx.draw_reach(world, high, self.chest(target, v), aura, "tentacle", 1)
        elif f < 56:
            # Hierophant unravels into a ribbon that slips into the victim's mouth.
            t = (f - 18) / 38
            alpha = max(0, round(220 * (1 - t)))
            self.body(world, user, hg_spot, "dash", 0, right, stand=True, alpha=alpha)
            start = self.chest(user, hg_spot, stand=True)
            tip = start + (mouth - start) * min(1.0, t * 1.3)
            vfx.draw_reach(world, start, tip, aura, "tentacle", 2)
        elif f < 110:
            # Inside: a green light throbs in the victim's chest.
            pulse = 0.5 + 0.5 * math.sin(f * 0.35)
            glow = tuple(round(c * (0.3 + 0.5 * pulse)) for c in aura)
            blit_glow(world, radial_glow(12, glow), self.chest(target, v))
        else:
            # The emeralds burst out of the victim.
            t = f - 110
            center = self.chest(target, v, lift=lift)
            for i in range(12):
                direction = Vec2.from_angle(i * math.tau / 12 + 0.3)
                gem = center + direction * (6 + t * 3.2)
                vfx.draw_projectile(world, "gem", gem, direction, 3, aura)


class CrossfireSpecial(CutscenePlayer):
    """Magician's Red spreads its arms and the ankhs light up one by one in a ring round
    the opponent; the ring turns, then every ankh comes in, one after the other, and
    what is in the middle goes up in a single blaze."""

    length = 252
    ANKHS = 6
    RING = 34
    LIT = 92  # all of them are burning in the ring by now
    VOLLEY = 140  # they start coming in
    BLAZE = 196

    def ankh(self, i: int, f: int) -> Vec2:
        """Where ankh `i` is: lit in its place on the ring, turning, then flying in."""
        hit = self.chest(self.scene.target, self.v)
        angle = math.tau * i / self.ANKHS + f * 0.03
        radius = self.RING
        start = self.VOLLEY + i * 8
        if f >= start:
            radius *= max(0.0, 1.0 - (f - start) / 8)
        return hit + Vec2.from_angle(angle, radius)

    def stand_spot(self) -> Vec2:
        return self.u + Vec2(-self.side * 10, -4)

    def camera(self, f):
        if f < 34:
            return self.u + Vec2(0, -18), 3  # Avdol, and the bird rising behind him
        return self.v + Vec2(0, -12), 2

    def cue(self, f):
        fx = self.fx
        hit = self.chest(self.scene.target, self.v)
        if f == 1:
            self.shout(text.CROSSFIRE_SPECIAL_LINE, scale=2, life=60)
        if 20 <= f < self.LIT and (f - 20) % 12 == 0:
            i = (f - 20) // 12
            if i < self.ANKHS:
                spot = self.ankh(i, f)
                fx.add(vfx.Ring(spot, vfx.FIRE, 1.6, 12, 2))
                fx.add(vfx.Flash(spot, 10, vfx.FIRE_LIGHT, 6))
        if f == self.LIT:
            self.world_words.menace(self.head(self.scene.target, self.v), 1)
        for i in range(self.ANKHS):
            if f == self.VOLLEY + i * 8 + 8:
                fx.add(vfx.Flash(hit, 22, vfx.FIRE, 8))
                spit = Vec2(self.rng.uniform(-1.4, 1.4), self.rng.uniform(-1.6, -0.2))
                fx.add(vfx.Dust(hit, spit, 3, 18, vfx.FIRE))
                self.shake = max(self.shake, 6)
        if f == self.BLAZE:
            fx.add(vfx.Flash(hit, 70, vfx.FIRE_CORE, 18))
            fx.add(vfx.Ring(hit, vfx.FIRE, 5.5, 30, 4))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.FLARE, hit + Vec2(0, -18), sfx.FIRE, 3, 50, 0.2, 2)
            self.flash, self.shake = 14, 20
        if f > self.BLAZE and f % 5 == 0:
            spit = Vec2(self.rng.uniform(-1.2, 1.2), self.rng.uniform(-1.8, -0.6))
            fx.add(vfx.Dust(hit, spit, 2, 22, vfx.FIRE))

    def negative(self, f):
        return self.BLAZE <= f < self.BLAZE + 3

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        rise = min(1.0, f / 24)
        self.body(world, user, self.stand_spot(), "pose", 2, right, lift=6 * rise, stand=True)
        self.body(world, user, self.u, "special", 2, right)
        self.victim(world, f)
        hit = self.chest(self.scene.target, self.v)
        for i in range(self.ANKHS):
            lit_at = 20 + i * 12
            gone_at = self.VOLLEY + i * 8 + 8
            if f < lit_at or f >= gone_at:
                continue
            spot = self.ankh(i, f)
            vfx.draw_projectile(world, "ankh", spot, hit - spot, 6, vfx.FIRE)
        if f >= self.BLAZE:
            grow = min(1.0, (f - self.BLAZE) / 18)
            vfx.draw_flame_burst(world, hit, 8 + 22 * grow, f)
        elif f >= self.VOLLEY + 8:
            vfx.draw_body_ablaze(world, self.v, 40, f, 3)


class HermitOverdrive(CutscenePlayer):
    """The vine has caught. Hermit Purple winds round the opponent, lifts them and brings
    them down on the floor; the Ripple runs along the vine; one pull, and they arrive
    under the edge of his hand."""

    length = 240
    BOUND = 34
    LIFT = 52
    SLAM = 84
    PULSE = 100
    PULL = 160
    FINISH = 200
    HAMON = (255, 228, 120)

    def where(self, f) -> tuple[Vec2, float]:
        """The opponent's feet and how high off the floor they are, at frame `f`."""
        if f < self.LIFT:
            return self.v, 0.0
        if f < self.SLAM:
            t = (f - self.LIFT) / (self.SLAM - self.LIFT)
            return self.v, 34 * math.sin(t * math.pi) if t < 0.8 else 34 * (1 - t) * 3
        if f < self.PULL:
            return self.v, 0.0
        t = min(1.0, (f - self.PULL) / (self.FINISH - self.PULL - 6))
        arrive = self.u + Vec2(self.side * 18, 0)
        return self.v + (arrive - self.v) * (t * t), 0.0

    def camera(self, f):
        if f < self.BOUND:
            return self.v + Vec2(0, -10), 3  # the vines closing round them
        if f < self.PULL:
            return (self.u + self.v) * 0.5, 2
        return self.u + Vec2(self.side * 10, -12), 3

    def cue(self, f):
        fx = self.fx
        pos, _ = self.where(f)
        hit = self.chest(self.scene.target, pos)
        if f == 1:
            self.shout(text.HERMIT_BIND_LINE, scale=2, life=44)
        if f == self.BOUND:
            self.world_words.add(sfx.GA, hit + Vec2(0, -8), "impact", 2, 26, 0.3, 2)
            self.shake = 4
        if f == self.SLAM:
            fx.add(vfx.Ring(self.v, (220, 214, 232), 4.0, 20, 2))
            self.world_words.add(sfx.DOGO, self.v + Vec2(0, -14), "impact", 3, 40, 0.2, 2)
            self.shake = 14
        if self.PULSE <= f < self.PULL and (f - self.PULSE) % 14 == 0:
            fx.add(vfx.Flash(hit, 10, self.HAMON, 6))
            self.world_words.add(sfx.CRACKLE, hit + Vec2(0, -10), "impact", 2, 20, 0.35, 2)
        if f == self.PULL:
            self.shout(text.HERMIT_RIPPLE_LINE, scale=2, life=40)
            fx.add(vfx.Ring(self.chest(self.scene.user, self.u), self.HAMON, 2.4, 18, 2))
        if f == self.FINISH:
            fx.add(vfx.Flash(hit, 54, self.HAMON, 14))
            fx.add(vfx.Ring(hit, self.HAMON, 5.0, 26, 3))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.BAKI, hit + Vec2(0, -16), "impact", 3, 48, 0.2, 2)
            self.flash, self.shake = 14, 18

    def negative(self, f):
        return self.FINISH <= f < self.FINISH + 3

    def scene_draw(self, world, f):
        user, target, right = self.scene.user, self.scene.target, self.side > 0
        pos, lift = self.where(f)
        anim = "heavy" if f >= self.FINISH - 6 else "special"
        self.body(world, user, self.u, anim, 2, right)
        jitter = Vec2(self.rng.choice((-1, 0, 1)), 0) if f % 4 < 2 else Vec2()
        self.body(world, target, pos + jitter, "hurt", 0, self.side < 0, lift=lift)
        if f >= self.FINISH:
            return  # let go: the chop is all there is to see
        hand = self.chest(user, self.u) + Vec2(self.side * 6, 2)
        held = self.chest(target, pos, lift=lift)
        vfx.draw_reach(world, hand, held, vfx.VINE, "vine", 2)
        # The coils round the body, tighter as they close.
        coils = 1 if f < self.BOUND // 2 else (2 if f < self.BOUND else 3)
        for i in range(coils):
            box = pygame.Rect(0, 0, 15, 5)
            box.center = (round(held.x), round(held.y - 6 + i * 6))
            pygame.draw.ellipse(world, OUTLINE, box.inflate(2, 2), 3)
            pygame.draw.ellipse(world, vfx.VINE, box, 1)
        if self.PULSE <= f < self.PULL:
            # The Ripple on its way down the vine, one spark after another.
            t = ((f - self.PULSE) % 14) / 14
            spark = hand + (held - hand) * t
            blit_glow(world, radial_glow(7, (150, 120, 30)), (spark.x, spark.y))
            world.set_at((round(spark.x), round(spark.y)), self.HAMON)
