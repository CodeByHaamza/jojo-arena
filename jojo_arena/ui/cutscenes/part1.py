"""The cutscenes of Phantom Blood."""

from __future__ import annotations

import math

import pygame

from jojo_arena.engine.effects import blit_glow, radial_glow
from jojo_arena.engine.geometry import Vec2
from jojo_arena.ui import sfx, text, vfx
from jojo_arena.ui.cutscenes.base import OUTLINE, CutscenePlayer

HAMON_GOLD = (255, 214, 80)


class SunlightYellowOverdrive(CutscenePlayer):
    """The Hamon fist landed: Jonathan breathes in, the Hamon blazes in his fists like the
    sun, then the barrage, and the last blow sends the sunlight through the opponent."""

    length = 216
    BREATH_END = 66
    FINAL = 168

    def camera(self, f):
        if f < 16:
            return (self.u + self.v) * 0.5, 2
        if f < self.BREATH_END:
            return self.u + Vec2(0, -24), 2
        return (self.u + self.v) * 0.5 + Vec2(0, -12), 2

    def puncher(self) -> Vec2:
        """Where Jonathan stands to punch: right up against the opponent."""
        return self.v - Vec2(self.side * 20, 0)

    def cue(self, f):
        fx, user = self.fx, self.scene.user
        hit = self.chest(self.scene.target, self.v)
        if f == 1:
            self.world_words.add(sfx.DON, self.head(self.scene.target, self.v), "impact", 2, 30)
            fx.add(vfx.Flash(hit, 16, HAMON_GOLD))
            fx.focus(hit, heavy=True)
            self.shake = 8
        if 16 <= f < self.BREATH_END and f % 8 == 0:
            chest = self.chest(user, self.u)
            fx.add(vfx.Ring(chest, HAMON_GOLD, 1.8, 20, 1))
            fx.add(vfx.Flash(chest + Vec2(self.side * 8, 2), 10, HAMON_GOLD, 6))
        if f == 20:
            self.world_words.add(sfx.BREATH, self.head(user, self.u), sfx.HAMON, 2, 46, 0.3)
        if f == 30:
            self.shout("SUNLIGHT YELLOW", (240, 50), 3, 60)
        if f == 50:
            self.shout("OVERDRIVE !!", (240, 78), 4, 60)
        if self.BREATH_END <= f < self.FINAL and f % 3 == 0:
            spot = hit + Vec2(self.rng.uniform(-8, 8), self.rng.uniform(-10, 8))
            fx.add(vfx.Flash(spot, 10, HAMON_GOLD, 5))
            if f % 9 == 0:
                style = sfx.HAMON
                where = Vec2(240 + self.rng.uniform(-170, 170), self.rng.uniform(46, 224))
                self.words.add("OVERDRIVE", where, style, self.rng.choice((2, 2, 3)), 22, 0.6, 1)
            if f % 12 == 0:
                fx.add(vfx.Ring(hit, HAMON_GOLD, 2.8, 14, 2))
            self.shake = max(self.shake, 2)
        if f == self.FINAL:
            fx.add(vfx.Flash(hit, 44, HAMON_GOLD, 14))
            fx.add(vfx.Ring(hit, HAMON_GOLD, 4.5, 24, 3))
            fx.add(vfx.Ring(hit, (255, 250, 220), 3.0, 20, 2))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.DOGO, hit + Vec2(0, -14), "impact", 3, 46, 0.2, 2)
            self.flash, self.shake = 9, 18
        if f > self.FINAL and f % 7 == 0:
            spot = hit + Vec2(self.rng.uniform(-10, 10), self.rng.uniform(-12, 8))
            self.world_words.add(sfx.CRACKLE, spot, sfx.HAMON, 2, 20, 0.5, 1)
            fx.add(vfx.Flash(spot, 12, HAMON_GOLD, 6))

    def negative(self, f):
        return self.FINAL <= f < self.FINAL + 3  # the impact frames

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        hit = self.chest(self.scene.target, self.v)
        if f < self.BREATH_END:
            self.victim(world, f)
            anim, frame = ("heavy_overdrive", 2) if f < 16 else ("breathe", (f // 10) % 2)
            self.body(world, user, self.u, anim, frame, right)
            if f >= 16:
                # Hamon gathering in his fists: a glow that grows like a small sun.
                chest = self.chest(user, self.u) + Vec2(self.side * 7, 4)
                glow = 10 + min(14, (f - 16) // 3)
                blit_glow(world, radial_glow(glow, (150, 110, 20)), (chest.x, chest.y))
            return
        spot = self.puncher()
        if f < self.FINAL:
            frame = 1 + (f // 3) % 2
            self.victim(world, f)
            self.body(world, user, spot, "light", frame, right)
            vfx.draw_flurry(
                world,
                self.chest(user, spot),
                Vec2(self.side, 0),
                HAMON_GOLD,
                f * 13,
                30,
                8,
                "fists",
            )
        else:
            knocked = self.v + Vec2(self.side * min(30, (f - self.FINAL) * 3), 0)
            self.body(world, self.scene.target, knocked, "hurt", 1, self.side < 0)
            self.body(world, user, spot, "heavy_overdrive", 3, right)
            blit_glow(world, radial_glow(20, (140, 100, 20)), (hit.x, hit.y))


class TornadoOverdrive(CutscenePlayer):
    """The kick landed: Zeppeli spins up into the air in a whirl of Hamon, then dives
    heel first onto the opponent, and the ripples go through them."""

    length = 180
    RISE_END = 70
    DIVE_END = 94

    def camera(self, f):
        if f < 16:
            return (self.u + self.v) * 0.5, 2
        if f < self.RISE_END:
            return self.u + Vec2(0, -40), 2
        return self.v + Vec2(0, -22), 2

    def lift(self, f) -> float:
        if f < 16:
            return 0.0
        if f < self.RISE_END:
            return min(44.0, (f - 16) * 1.3)
        if f < self.DIVE_END:
            return 44.0 * (1 - (f - self.RISE_END) / (self.DIVE_END - self.RISE_END))
        return 0.0

    def spot(self, f) -> Vec2:
        if f < self.RISE_END:
            return self.u
        if f < self.DIVE_END:
            t = (f - self.RISE_END) / (self.DIVE_END - self.RISE_END)
            return self.u + (self.v - Vec2(self.side * 12, 0) - self.u) * t
        return self.v - Vec2(self.side * 22, 0)

    def cue(self, f):
        fx, user = self.fx, self.scene.user
        hit = self.chest(self.scene.target, self.v)
        if f == 1:
            self.world_words.add(sfx.DON, self.head(self.scene.target, self.v), "impact", 2, 30)
            fx.add(vfx.Flash(hit, 16, HAMON_GOLD))
            fx.focus(hit, heavy=True)
            self.shake = 8
        if 16 <= f < self.RISE_END and f % 6 == 0:
            chest = self.chest(user, self.u, lift=self.lift(f))
            fx.add(vfx.Ring(chest, HAMON_GOLD, 2.0, 16, 1))
        if f == 24:
            self.shout("TORNADO", (240, 52), 4, 56)
        if f == 46:
            self.shout("OVERDRIVE !", (240, 84), 4, 56)
        if f == self.RISE_END:
            direction = (self.v - self.u).normalized()
            fx.add(vfx.SpeedLines(self.chest(user, self.u, lift=40), direction, HAMON_GOLD, 14))
        if f == self.DIVE_END:
            fx.add(vfx.Flash(hit, 42, HAMON_GOLD, 14))
            fx.add(vfx.Ring(hit, HAMON_GOLD, 4.5, 24, 3))
            fx.focus(hit, heavy=True)
            fx.dust(self.v, 12, 2.0, 2)
            self.world_words.add(sfx.DOGO, hit + Vec2(0, -14), "impact", 3, 46, 0.2, 2)
            self.flash, self.shake = 9, 18
        if f > self.DIVE_END and f % 8 == 0:
            fx.add(vfx.Ring(hit, HAMON_GOLD, 2.4, 16, 2))
            spot = hit + Vec2(self.rng.uniform(-10, 10), self.rng.uniform(-12, 8))
            self.world_words.add(sfx.CRACKLE, spot, sfx.HAMON, 2, 20, 0.5, 1)

    def negative(self, f):
        return self.DIVE_END <= f < self.DIVE_END + 3

    def scene_draw(self, world, f):
        user = self.scene.user
        lift, spot = self.lift(f), self.spot(f)
        if f < self.DIVE_END:
            self.victim(world, f)
            # Spinning: he turns around every few frames as he rises.
            facing = self.side > 0 if f < 16 or f >= self.RISE_END else (f // 4) % 2 == 0
            frame = 2 if f >= self.RISE_END else 1
            self.body(world, user, spot, "kick_high", frame, facing, lift=lift)
            if 16 <= f < self.DIVE_END:
                center = self.chest(user, spot, lift=lift)
                for i in range(3):
                    angle = f * 0.5 + i * math.tau / 3
                    a = center + Vec2(math.cos(angle) * 14, math.sin(angle) * 6)
                    b = center + Vec2(math.cos(angle + 0.9) * 14, math.sin(angle + 0.9) * 6)
                    pygame.draw.line(world, HAMON_GOLD, a.as_ints(), b.as_ints(), 2)
            return
        knocked = self.v + Vec2(self.side * min(26, (f - self.DIVE_END) * 2), 0)
        self.body(world, self.scene.target, knocked, "hurt", 1, self.side < 0)
        self.body(world, user, spot, "pose", 0, self.side > 0)


BLOOD_RED = (210, 24, 48)


class Absorption(CutscenePlayer):
    """The grab took hold: Dio's fingers sink into the opponent's neck and he drinks, the
    heart pounding, the blood streaming up his arm, until he lets the body drop."""

    length = 192
    RELEASE = 172

    def camera(self, f):
        if f < 14:
            return (self.u + self.v) * 0.5, 2
        return (self.u + self.v) * 0.5 + Vec2(0, -18), 2

    def grip(self) -> Vec2:
        """Where Dio stands: right against his prey."""
        return self.v - Vec2(self.side * 14, 0)

    def cue(self, f):
        fx, user = self.fx, self.scene.user
        hit = self.chest(self.scene.target, self.v) + Vec2(0, -8)
        if f == 1:
            self.world_words.add(sfx.DON, self.head(self.scene.target, self.v), "impact", 2, 30)
            fx.add(vfx.Flash(hit, 16, BLOOD_RED))
            fx.focus(hit, heavy=True)
            self.shake = 8
        if f == 18:
            self.shout("WRYYYYY !", (240, 54), 4, 70)
        if 20 <= f < self.RELEASE and f % 16 == 4:
            self.world_words.add(sfx.HEARTBEAT, hit + Vec2(-self.side * 10, -6), sfx.BLOOD, 2, 22)
            fx.add(vfx.Ring(hit, BLOOD_RED, 2.2, 14, 2))
            self.shake = max(self.shake, 3)
        if f == 110:
            self.world_words.menace(self.chest(user, self.grip()), -self.side)
        if f == self.RELEASE:
            fx.add(vfx.Flash(hit, 34, BLOOD_RED, 12))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.DON, hit + Vec2(0, -12), "impact", 3, 40, 0.2, 2)
            self.flash, self.shake = 6, 14

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        target = self.scene.target
        if f >= self.RELEASE:
            fallen = self.v + Vec2(self.side * min(20, (f - self.RELEASE) * 2), 0)
            self.body(world, target, fallen, "ko", 1, self.side < 0)
            self.body(world, user, self.grip(), "pose", 0, right)
            return
        self.victim(world, f)
        spot = self.grip() if f >= 10 else self.u + (self.grip() - self.u) * (f / 10)
        self.body(world, user, spot, "grab", 1 if f >= 10 else 0, right)
        if f < 14:
            return
        neck = self.chest(target, self.v) + Vec2(-self.side * 2, -9)
        hand = self.chest(user, spot) + Vec2(self.side * 8, -4)
        # The blood, in drops climbing from the neck up the fingers.
        for k in range(7):
            t = ((f * 2 + k * 11) % 44) / 44
            point = neck + (hand - neck) * t + Vec2(0, math.sin(t * 6.3 + k) * 2)
            pygame.draw.circle(world, OUTLINE, point.as_ints(), 3)
            pygame.draw.circle(world, BLOOD_RED, point.as_ints(), 2)
            world.set_at((point + Vec2(-1, -1)).as_ints(), (255, 120, 130))
        pulse = 0.5 + 0.5 * math.sin(f * 0.4)
        glow = tuple(round(c * (0.25 + 0.25 * pulse)) for c in BLOOD_RED)
        blit_glow(world, radial_glow(18, glow), self.chest(user, spot).as_ints())


HAIR_DARK = (40, 30, 52)


class HairDance(CutscenePlayer):
    """The hair caught: it spreads all around the opponent, then pierces from every side
    at once and drinks."""

    length = 180
    PIERCE = 96

    def camera(self, f):
        if f < 14:
            return (self.u + self.v) * 0.5, 2
        return self.v + Vec2(0, -20), 2

    def roots(self, f: int) -> list[Vec2]:
        """Where the locks come from: a ring around the victim, closing in."""
        spread = 54 - min(20, f * 0.25)
        return [
            self.v
            + Vec2(math.cos(i * math.tau / 9 + 0.3) * spread, math.sin(i * math.tau / 9) * 22)
            for i in range(9)
        ]

    def cue(self, f):
        fx = self.fx
        hit = self.chest(self.scene.target, self.v)
        if f == 1:
            self.world_words.add(sfx.DON, self.head(self.scene.target, self.v), "impact", 2, 30)
            fx.add(vfx.Flash(hit, 14))
            self.shake = 6
        if f == 20:
            self.world_words.menace(hit, 1)
            self.world_words.menace(hit, -1)
        if f == self.PIERCE:
            fx.add(vfx.Flash(hit, 30, (230, 40, 60), 10))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.DOGO, hit + Vec2(0, -14), "impact", 3, 44, 0.2, 2)
            self.flash, self.shake = 6, 14
        if f > self.PIERCE and f % 14 == 0:
            self.world_words.add(sfx.HEARTBEAT, hit + Vec2(0, -18), sfx.BLOOD, 2, 22)
            fx.add(vfx.Ring(hit, (210, 24, 48), 2.0, 12, 2))

    def negative(self, f):
        return self.PIERCE <= f < self.PIERCE + 3

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        self.body(world, user, self.u, "special", 2, right)
        self.victim(world, f)
        hit = self.chest(self.scene.target, self.v)
        head = self.chest(user, self.u) + Vec2(0, -14)
        for i, root in enumerate(self.roots(f)):
            # Each lock runs from Bruford's head round to its spot, then stabs in.
            lift = root + Vec2(0, -18 - (i % 3) * 6)
            vfx.draw_reach(world, head, lift, HAIR_DARK, "hair", 1)
            if f >= self.PIERCE:
                vfx.draw_reach(
                    world, lift, hit + Vec2((i - 4) * 1.5, (i % 3) - 1), HAIR_DARK, "hair", 1
                )


class NeckBreaker(CutscenePlayer):
    """The grip took hold: the chain goes round the opponent's neck, Tarkus throws all his
    weight back on it, and pulls."""

    length = 180
    SNAP = 140

    def camera(self, f):
        if f < 14:
            return (self.u + self.v) * 0.5, 2
        return (self.u + self.v) * 0.5 + Vec2(0, -16), 2

    def puller(self, f: int) -> Vec2:
        """Tarkus steps back, pulling."""
        back = min(26.0, max(0, f - 40) * 0.4)
        return self.u - Vec2(self.side * back, 0)

    def cue(self, f):
        fx = self.fx
        hit = self.chest(self.scene.target, self.v) + Vec2(0, -8)
        if f == 1:
            self.world_words.add(sfx.DON, self.head(self.scene.target, self.v), "impact", 2, 30)
            fx.add(vfx.Flash(hit, 14))
            self.shake = 6
        if f == 24:
            self.world_words.add(sfx.RATTLE, hit + Vec2(0, -14), "impact", 3, 40, 0.2, 2)
        if 44 <= f < self.SNAP and f % 12 == 0:
            self.world_words.menace(self.chest(self.scene.user, self.puller(f)), -self.side)
            self.shake = max(self.shake, 3)
        if f == self.SNAP:
            fx.add(vfx.Flash(hit, 34, (255, 255, 255), 10))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.BAKI, hit + Vec2(0, -12), "impact", 3, 46, 0.2, 2)
            self.flash, self.shake = 8, 18

    def negative(self, f):
        return self.SNAP <= f < self.SNAP + 3

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        spot = self.puller(f)
        anim = "grab" if f < 40 else "guard"
        self.body(world, user, spot, anim, 1 if f < 40 else 0, right)
        self.victim(world, f)
        neck = self.chest(self.scene.target, self.v) + Vec2(0, -10)
        hands = self.chest(user, spot) + Vec2(self.side * 6, -4)
        if f >= 18:
            vfx.draw_chain(world, hands, neck, sag=0 if f >= 44 else 4)
            # The chain round the neck.
            for i in range(6):
                angle = i * math.tau / 6
                link = neck + Vec2(math.cos(angle) * 5, math.sin(angle) * 2)
                vfx.draw_chain(world, link, link + Vec2(1, 0))


class ScarfTrap(CutscenePlayer):
    """The scarf caught: it wraps round and round the opponent, then Lisa Lisa runs her
    Hamon through it, and the whole bundle blazes."""

    length = 180
    BLAZE = 120

    def camera(self, f):
        if f < 14:
            return (self.u + self.v) * 0.5, 2
        return self.v + Vec2(0, -18), 2

    def cue(self, f):
        fx = self.fx
        hit = self.chest(self.scene.target, self.v)
        if f == 1:
            self.world_words.add(sfx.DON, self.head(self.scene.target, self.v), "impact", 2, 30)
            fx.add(vfx.Flash(hit, 14))
            self.shake = 6
        if 30 <= f < self.BLAZE and f % 18 == 0:
            self.world_words.menace(hit, 1 if f % 36 else -1)
        if f == self.BLAZE - 20:
            self.shout(text.SCARF_TRAP_LINE, scale=2, life=40)
        if f == self.BLAZE:
            fx.add(vfx.Flash(hit, 34, (255, 220, 80), 12))
            fx.add(vfx.Ring(hit, (255, 220, 80), 4.0, 18, 3))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.CRACKLE, hit + Vec2(0, -16), sfx.HAMON, 3, 46, 0.2, 2)
            self.flash, self.shake = 8, 16
        if f > self.BLAZE and f % 10 == 0:
            fx.add(vfx.Ring(hit, (255, 214, 80), 2.0, 12, 1))

    def negative(self, f):
        return self.BLAZE <= f < self.BLAZE + 3

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        self.body(world, user, self.u, "special", 2, right)
        self.victim(world, f)
        hit = self.chest(self.scene.target, self.v)
        hands = self.chest(user, self.u) + Vec2(self.side * 6, 0)
        kind = "scarf_spear" if f >= self.BLAZE else "scarf"
        vfx.draw_reach(world, hands, hit, (168, 40, 58), kind, 2)
        # The scarf wound round the victim, more turns as it goes.
        turns = min(5, f // 16)
        for i in range(turns):
            y = hit.y - 12 + i * 5
            band = pygame.Rect(round(hit.x) - 8, round(y), 16, 3)
            pygame.draw.rect(world, (23, 18, 31), band.inflate(2, 2))
            color = (255, 220, 110) if f >= self.BLAZE and (f // 3 + i) % 2 else (168, 40, 58)
            pygame.draw.rect(world, color, band)


class EyeBarrage(CutscenePlayer):
    """The first jet struck: Straizo opens his eyes wide and fires jet after jet,
    sweeping the whole screen, until the last one pierces through."""

    length = 170
    LAST = 132

    def camera(self, f):
        if f < 30:
            return self.u + Vec2(0, -24), 3  # close on the eyes
        return (self.u + self.v) * 0.5, 2

    def cue(self, f):
        fx = self.fx
        hit = self.chest(self.scene.target, self.v)
        if f == 1:
            self.shake = 4
            self.world_words.add(
                sfx.MENACE * 2, self.head(self.scene.user, self.u), "menace", 2, 30
            )
        if f == 18:
            self.shout(text.EYE_BARRAGE_LINE, scale=2, life=40)
        if 30 <= f < self.LAST and f % 6 == 0:
            fx.add(vfx.Flash(hit + Vec2(self.rng.randint(-8, 8), self.rng.randint(-10, 6)), 10))
            self.shake = max(self.shake, 3)
        if f == self.LAST:
            fx.add(vfx.Flash(hit, 34, (255, 255, 255), 10))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.DOGO, hit + Vec2(0, -14), "impact", 3, 46, 0.2, 2)
            self.flash, self.shake = 8, 16

    def negative(self, f):
        return self.LAST <= f < self.LAST + 3

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        self.body(world, user, self.u, "special", 1, right)
        self.victim(world, f)
        if f < 30:
            return
        eyes = self.head(user, self.u) + Vec2(self.side * 3, 9)
        hit = self.chest(self.scene.target, self.v)
        color = self.aura(user)
        if f < self.LAST and f % 3 != 2:
            # Jets sweeping across, most of them on target.
            sweep = math.sin(f * 0.7) * 40
            tip = hit + Vec2(self.side * 30, sweep)
            vfx.draw_reach(world, eyes, tip, color, "beam", 1)
        if f >= self.LAST and f < self.LAST + 10:
            far = hit + (hit - eyes).normalized() * 120
            vfx.draw_reach(world, eyes, far, color, "beam", 2)
