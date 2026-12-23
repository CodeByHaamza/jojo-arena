"""The cutscenes of Battle Tendency."""

from __future__ import annotations

import math

import pygame

from jojo_arena.engine.effects import blit_glow, radial_glow
from jojo_arena.engine.geometry import Vec2
from jojo_arena.ui import sfx, sound_pack, text, vfx
from jojo_arena.ui.cutscenes.base import OUTLINE, CutscenePlayer


class AtmosphericRift(CutscenePlayer):
    """Final Mode. The growths on his wind armour drag the air of the whole room into
    him; it is compressed inside his body, which is what tears him up, and it comes back
    out through the horn on his brow as a vortex that cuts stone."""

    length = 240
    WIND_UP = 70  # the air starts turning
    RIFT = 150  # the blade leaves him
    WIND = (196, 226, 236)
    BLOOD = (168, 36, 48)

    def camera(self, f):
        if f < self.WIND_UP:
            return self.u + Vec2(0, -20), 3  # close on him opening himself up
        if f < self.RIFT:
            return (self.u + self.v) * 0.5, 2
        return self.v + Vec2(0, -14), 2

    def horn(self) -> Vec2:
        """The tip of the horn on his brow, where it all comes back out."""
        return self.head(self.scene.user, self.u, 4)

    def cue(self, f):
        fx, chest = self.fx, self.chest(self.scene.user, self.u)
        if f == 1:
            self.shout(text.FINAL_MODE_LINE, scale=2, life=46)
        if 12 <= f < self.WIND_UP and f % 5 == 0:
            # The room's air pulled into him, and his own blood going the other way.
            drift = Vec2(self.rng.uniform(-0.7, 0.7), self.rng.uniform(-1.1, -0.3))
            fx.add(vfx.Dust(chest + Vec2(self.rng.randint(-8, 8), 0), drift, 2, 16, self.BLOOD))
        if f == self.WIND_UP:
            fx.add(vfx.Ring(self.horn(), self.WIND, 3.0, 20, 2))
            self.world_words.menace(self.head(self.scene.user, self.u), 1)
            self.shake = 4
        if self.WIND_UP < f < self.RIFT and f % 9 == 0:
            fx.add(vfx.Ring(self.horn(), self.WIND, 2.2, 16, 1))
        if f == self.RIFT:
            hit = self.chest(self.scene.target, self.v)
            fx.add(vfx.Ring(self.horn(), self.WIND, 4.0, 22, 2))
            fx.add(vfx.Flash(hit, 40, self.WIND, 12))
            fx.add(vfx.Ring(hit, self.WIND, 5.0, 26, 3))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.DON, hit + Vec2(0, -16), "impact", 3, 46, 0.2, 2)
            self.flash, self.shake = 10, 18
        if f > self.RIFT and f % 8 == 0:
            drift = Vec2(self.rng.uniform(-1.4, 1.4), self.rng.uniform(-1.0, 0.2))
            fx.add(vfx.Dust(self.chest(self.scene.target, self.v), drift, 2, 18, self.WIND))

    def negative(self, f):
        return self.RIFT <= f < self.RIFT + 3

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        anim = "pose" if f < self.WIND_UP else "heavy"
        self.body(world, user, self.u, anim, 2, right)
        if f >= self.RIFT:
            self.victim(world, f)
        horn = self.horn()
        if 12 <= f < self.RIFT:
            # The air of the room dragged in: rings closing on the horn, tighter and
            # tighter, while his own body gives way under the pressure.
            turn = min(1.0, (f - 12) / (self.RIFT - 12))
            for i in range(5):
                radius = round(30 - 24 * turn + i * 4)
                offset = Vec2(math.sin(f * 0.3 + i) * 2, math.cos(f * 0.3 + i) * 2)
                pygame.draw.circle(world, self.WIND, (horn + offset).as_ints(), max(2, radius), 1)
            if f % 9 < 4:  # the body tearing under what it is holding
                for i in range(3):
                    cut = self.chest(user, self.u) + Vec2(self.rng.randint(-7, 7), i * 4 - 4)
                    world.fill(self.BLOOD, (round(cut.x), round(cut.y), 2, 1))
        if f >= self.RIFT:
            # And out of the horn: a blade of vacuum laid across the whole arena.
            reach = min(1.0, (f - self.RIFT) / 10)
            tip = horn + Vec2(self.side * 240 * reach, 0)
            pygame.draw.line(world, OUTLINE, horn.as_ints(), tip.as_ints(), 7)
            pygame.draw.line(world, self.WIND, horn.as_ints(), tip.as_ints(), 3)
            pygame.draw.line(world, (255, 255, 255), horn.as_ints(), tip.as_ints(), 1)


class EsidisiTears(CutscenePlayer):
    """He holds them, and then he starts to cry - and what comes out of his eyes is the
    same blood that runs in his arms, at five hundred degrees. It falls on them."""

    length = 228
    WEEP = 60
    RAIN = 130
    BLOOD = (224, 74, 44)
    STEAM = (255, 196, 120)

    def camera(self, f):
        if f < self.WEEP:
            return self.u + Vec2(0, -26), 3  # close on his face
        return (self.u + self.v) * 0.5, 2

    def cue(self, f):
        fx = self.fx
        eyes = self.head(self.scene.user, self.u, 4)
        hit = self.chest(self.scene.target, self.v)
        if f == 1:
            self.shout(text.ESIDISI_LINE, scale=2, life=50)
        if self.WEEP <= f < self.RAIN and f % 6 == 0:
            fall = Vec2(self.rng.uniform(-0.3, 0.3), self.rng.uniform(0.6, 1.2))
            fx.add(vfx.Dust(eyes + Vec2(self.rng.randint(-4, 4), 0), fall, 2, 20, self.BLOOD))
        if f == self.RAIN:
            self.world_words.add(sfx.CRACKLE, hit + Vec2(0, -18), "impact", 2, 44, 0.2, 2)
            self.flash, self.shake = 7, 12
        if f >= self.RAIN and f % 5 == 0:
            drop = hit + Vec2(self.rng.randint(-26, 26), -40)
            fx.add(vfx.Dust(drop, Vec2(0, self.rng.uniform(1.0, 1.8)), 2, 22, self.BLOOD))
            fx.add(vfx.Ring(hit, self.STEAM, 2.4, 14, 1))

    def negative(self, f):
        return self.RAIN <= f < self.RAIN + 3

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        self.body(world, user, self.u, "special" if f < self.RAIN else "heavy", 2, right)
        self.victim(world, f)
        if f < self.WEEP:
            return
        # The tears, falling from his eyes onto the ground between them.
        eyes = self.head(user, self.u, 4)
        for i in range(4):
            drop_y = eyes.y + ((f * 3 + i * 17) % 70)
            x = round(eyes.x + (-3 if i % 2 else 3))
            pygame.draw.line(world, self.BLOOD, (x, round(drop_y)), (x, round(drop_y) + 3), 1)
        if f >= self.RAIN:
            hit = self.chest(self.scene.target, self.v)
            for i in range(7):
                x = round(hit.x - 24 + i * 8 + (f % 3))
                top = round(hit.y - 44 + ((f * 5 + i * 13) % 44))
                pygame.draw.line(world, self.BLOOD, (x, top), (x, top + 5), 1)


class JoestarBlood(CutscenePlayer):
    """DIO has drunk a Joestar's blood and Jonathan's body is his at last: it fits, it
    truly fits; his heart beats it through him, the clock of The World turns back, and he
    has never felt so high. Nine seconds of stopped time are his now.

    The lines are those of that scene, as All-Star Battle R voices them: "なじむ 実に！
    なじむぞ" and "最高に「ハイ！」ってやつだ" (DIO's battle bank, original_06 and _05)."""

    length = 240
    BEAT = 84  # the first heartbeat of a body that is his now
    CLOCK = 120  # the clock of stopped time turns, nine strokes
    HIGH = 168  # "I feel... high!"
    BLOOD = (196, 24, 40)
    DEEP = (90, 8, 20)
    GOLD = (240, 196, 72)

    def camera(self, f):
        if f < self.BEAT:
            return self.head(self.scene.user, self.u) + Vec2(0, 4), 4  # on his face
        if f < self.HIGH:
            return self.chest(self.scene.user, self.u), 3
        return self.u + Vec2(0, -16), 2

    def cue(self, f):
        fx, user = self.fx, self.scene.user
        chest, head = self.chest(user, self.u), self.head(user, self.u)
        if f == 1:
            self.shout(text.DIO_BLOOD_LINE, scale=2, life=70)
        if f < self.HIGH and f % 3 == 0:
            # The blood rising into him from below, drop after drop.
            start = self.u + Vec2(self.rng.uniform(-22, 22), self.rng.uniform(4, 12))
            rise = Vec2((chest.x - start.x) * 0.03, -self.rng.uniform(0.9, 1.6))
            fx.add(vfx.Dust(start, rise, 2, 30, self.BLOOD))
        if f < self.BEAT and f % 10 == 0:
            self.world_words.menace(head, 1 if (f // 10) % 2 else -1)
        if f in (self.BEAT, self.BEAT + 14):
            # Two beats of a heart, his and Jonathan's at once.
            fx.add(vfx.Flash(chest, 34, self.BLOOD, 10))
            fx.add(vfx.Ring(chest, self.BLOOD, 3.0, 20, 2))
            self.world_words.add(sfx.DON, chest + Vec2(0, -16), "impact", 3, 30, 0.25, 2)
            self.shake = 10
        if f == self.CLOCK:
            self.world_words.add(sfx.DODODO, chest + Vec2(0, -26), "menace", 2, 40, 0.2, 2)
        if f == self.HIGH:
            sound_pack.say(sound_pack.generic_slot(self.view.fighter_defs[user].id, "awaken"))
            self.shout(text.DIO_HIGH_LINE, scale=3, life=64)
            fx.add(vfx.Flash(chest, 100, self.BLOOD, 22))
            fx.add(vfx.Ring(chest, self.GOLD, 5.0, 32, 3))
            fx.focus(chest, heavy=True)
            self.flash, self.shake = 16, 22
        if f > self.HIGH and f % 10 == 0:
            fx.add(vfx.Ring(chest, self.BLOOD, 4.0, 26, 2))

    def negative(self, f):
        return self.HIGH <= f < self.HIGH + 5

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        chest = self.chest(user, self.u)
        if f < self.HIGH:
            # The world reddens round him as the blood takes.
            tint = pygame.Surface(world.get_size(), pygame.SRCALPHA)
            tint.fill((*self.DEEP, min(110, f)))
            world.blit(tint, (0, 0))
        self.body(world, user, self.u, "pose" if f < self.HIGH else "special", 2, right)
        if self.BEAT <= f < self.HIGH + 30:
            self._clock(world, chest, f)
        blit_glow(world, radial_glow(round(10 + min(f, 160) * 0.12), self.DEEP), chest)

    def _clock(self, world, center, f):
        """The face of stopped time: twelve marks, and one hand turning back, nine
        strokes in all."""
        radius = 34
        pygame.draw.circle(world, self.GOLD, center.as_ints(), radius, 1)
        for mark in range(12):
            angle = math.tau * mark / 12
            a = center + Vec2.from_angle(angle, radius - 4)
            b = center + Vec2.from_angle(angle, radius)
            pygame.draw.line(world, self.GOLD, a.as_ints(), b.as_ints(), 1)
        strokes = min(9, max(0, (f - self.CLOCK) // 5))
        angle = -math.pi / 2 - math.tau * strokes / 12
        tip = center + Vec2.from_angle(angle, radius - 6)
        pygame.draw.line(world, self.BLOOD, center.as_ints(), tip.as_ints(), 2)


class UltimateThing(CutscenePlayer):
    """The Red Stone goes into the mask, the mask goes on, the light comes out of him -
    and what stands up afterwards is not a Pillar Man any more. The longest cutscene in
    the game, because it changes the rest of the fight."""

    length = 330
    STONE = 40  # the Red Stone of Aja settles into the mask
    MASK = 96  # the mask closes, the spikes drive in
    TEAR = 170  # the light tears its way out
    BURST = 206  # it wins
    WINGS = 250  # and he opens what he has become
    LIGHT = (255, 244, 200)
    HALO = (236, 160, 248)
    STONE_RED = (226, 54, 62)

    def camera(self, f):
        if f < self.MASK:
            return self.head(self.scene.user, self.u) + Vec2(0, 2), 4  # on his face
        if f < self.BURST:
            return self.u + Vec2(0, -20), 3
        return self.u + Vec2(0, -14), 2  # he fills the screen at the end

    def cue(self, f):
        fx, chest = self.fx, self.chest(self.scene.user, self.u)
        head = self.head(self.scene.user, self.u)
        if f == 1:
            self.shout(text.KARS_LINE, scale=2, life=60)
        if f == self.STONE:
            # The stone drops into its setting: one hard note, and the mask lights up.
            fx.add(vfx.Flash(head, 16, self.STONE_RED, 8))
            self.world_words.add(sfx.BAKI, head + Vec2(0, -10), "impact", 2, 26, 0.3, 2)
            self.shake = 4
        if self.STONE < f < self.MASK and f % 8 == 0:
            self.world_words.menace(head, 1)
        if f == self.MASK:
            # The spikes drive in. This is the part that kills anyone else.
            fx.add(vfx.Flash(head, 28, self.STONE_RED, 10))
            fx.add(vfx.Ring(head, self.HALO, 2.0, 18, 2))
            fx.focus(head, heavy=True)
            self.world_words.add(sfx.DOGO, head + Vec2(0, -12), "impact", 3, 36, 0.25, 2)
            self.flash, self.shake = 8, 14
        if self.MASK < f < self.TEAR and f % 9 == 0:
            fx.add(vfx.Ring(chest, self.HALO, 2.6, 20, 1))
            spit = Vec2(self.rng.uniform(-1.4, 1.4), self.rng.uniform(-1.8, -0.4))
            fx.add(vfx.Dust(chest, spit, 2, 22, self.HALO))
        if f == self.TEAR:
            self.shout(text.KARS_ULTIMATE_LINE, scale=2, life=56)
            self.shake = 10
        if self.TEAR <= f < self.BURST and f % 4 == 0:
            # The light is coming out of him now, not onto him.
            angle = self.rng.uniform(0, math.tau)
            spot = chest + Vec2.from_angle(angle, self.rng.uniform(8, 30))
            fx.add(vfx.Flash(spot, 10, self.LIGHT, 6))
        if f == self.BURST:
            fx.add(vfx.Flash(chest, 90, self.LIGHT, 20))
            fx.add(vfx.Ring(chest, self.LIGHT, 5.0, 30, 3))
            fx.focus(chest, heavy=True)
            self.world_words.add(sfx.DODODO, chest + Vec2(0, -18), sfx.HAMON, 3, 54, 0.2, 2)
            self.flash, self.shake = 18, 20
        if f == self.WINGS:
            fx.add(vfx.Ring(chest, self.LIGHT, 3.4, 26, 2))
            self.world_words.menace(chest + Vec2(0, -20), 2)
        if f > self.BURST and f % 14 == 0:
            fx.add(vfx.Ring(chest, self.LIGHT, 4.0, 26, 2))

    def negative(self, f):
        return self.BURST <= f < self.BURST + 5 or self.MASK <= f < self.MASK + 2

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        pose = "pose" if f < self.BURST else "special"
        self.body(world, user, self.u, pose, 2, right)
        if f >= self.BURST:
            self.victim(world, f)
        chest = self.chest(user, self.u)
        head = self.head(user, self.u)
        if f < self.MASK:
            # The mask, held before his face, with the Red Stone set into it.
            grow = min(1.0, f / self.STONE)
            vfx.draw_stone_mask(world, head + Vec2(0, -4), 0.5 + 0.5 * grow)
            if f >= self.STONE:
                pulse = 2 + (f % 10) // 5
                pygame.draw.circle(world, self.STONE_RED, head.as_ints(), pulse)
                blit_glow(world, radial_glow(10, (90, 20, 24)), head)
        if self.MASK <= f < self.BURST:
            # It is on him, and something underneath is pushing out.
            vfx.draw_stone_mask(world, head, 1.0)
            cracks = min(8, (f - self.MASK) // 8)
            for i in range(cracks):
                angle = math.tau * i / 8 + 0.3
                start = head + Vec2.from_angle(angle, 4)
                end = head + Vec2.from_angle(angle, 10 + (f - self.MASK) * 0.08)
                pygame.draw.line(world, self.LIGHT, start.as_ints(), end.as_ints(), 1)
        if f >= self.MASK:
            grow = min(1.0, (f - self.MASK) / 80)
            for i in range(12):
                angle = math.tau * i / 12 + f * 0.02
                tip = chest + Vec2.from_angle(angle, 14 + 54 * grow)
                color = self.LIGHT if f >= self.TEAR else self.HALO
                pygame.draw.line(world, color, chest.as_ints(), tip.as_ints(), 1)
        if f >= self.WINGS:
            # The wings, opening wider every frame: the shape he chose for himself.
            span = min(1.0, (f - self.WINGS) / 40)
            for way in (1, -1):
                root = chest + Vec2(way * 4, -2)
                for feather in range(5):
                    lift = -14 + feather * 6
                    tip = root + Vec2(way * (10 + 26 * span), lift - 10 * span)
                    pygame.draw.line(world, OUTLINE, root.as_ints(), tip.as_ints(), 3)
                    pygame.draw.line(world, self.LIGHT, root.as_ints(), tip.as_ints(), 1)


class SelfDestruct(CutscenePlayer):
    """He opens the plate on his chest, says the line, and the whole machine goes off.
    What is left of him is standing, because of course it is."""

    length = 204
    OPEN = 46
    BLOW = 110
    FIRE = (255, 180, 70)
    WHITE = (255, 246, 214)
    CHAIN = (6, 13, 21, 30)  # frames after the blast when the next charges go off
    PARTS = ((150, 156, 170), (96, 100, 116), (92, 88, 60), (60, 58, 40))  # steel, uniform

    def camera(self, f):
        if f < self.BLOW:
            return self.u + Vec2(0, -18), 3
        return (self.u + self.v) * 0.5, 2

    def cue(self, f):
        fx, chest = self.fx, self.chest(self.scene.user, self.u)
        if f == 1:
            self.shout(text.STROHEIM_LINE, scale=2, life=50)
        if self.OPEN <= f < self.BLOW and f % 8 == 0:
            spit = Vec2(self.rng.uniform(-1.0, 1.0), self.rng.uniform(-1.2, -0.2))
            fx.add(vfx.Dust(chest, spit, 2, 16, self.FIRE))
        if f == self.BLOW:
            fx.add(vfx.Flash(chest, 90, self.WHITE, 18))
            fx.add(vfx.Ring(chest, self.FIRE, 6.0, 30, 4))
            fx.explosion(chest, 64, ground=self.u, debris=self.PARTS, pieces=24)
            fx.focus(chest, heavy=True)
            self.world_words.add(sfx.DON, chest + Vec2(0, -14), "impact", 3, 50, 0.2, 2)
            self.flash, self.shake = 16, 22
        if f - self.BLOW in self.CHAIN:
            # The rest of the machinery going off, one charge after the other, out to
            # whoever stood too close.
            step = self.CHAIN.index(f - self.BLOW) + 1
            toward = self.chest(self.scene.target, self.v) - chest
            spot = chest + toward * (step / len(self.CHAIN))
            spot = spot + Vec2(self.rng.uniform(-14, 14), self.rng.uniform(-10, 10))
            fx.explosion(spot, self.rng.uniform(26, 38), ground=Vec2(spot.x, self.u.y + 2))
            self.world_words.add(sfx.BOOM, spot + Vec2(0, -14), "impact", 2, 30, 0.4, 1)
            self.shake = max(self.shake, 12)
        if f > self.BLOW and f % 4 == 0:
            fx.smoke_column(self.u + Vec2(0, -8), 36)

    def negative(self, f):
        return self.BLOW <= f < self.BLOW + 4

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        self.body(world, user, self.u, "pose", 2, right)
        if f >= self.BLOW:
            self.victim(world, f)
        chest = self.chest(user, self.u)
        if self.OPEN <= f < self.BLOW:
            # The chest plate hinged open, the charge glowing inside it.
            plate = pygame.Rect(round(chest.x) - 5, round(chest.y) - 4, 10, 9)
            pygame.draw.rect(world, OUTLINE, plate.inflate(2, 2))
            pulse = 0.5 + 0.5 * math.sin(f * 0.4)
            pygame.draw.rect(world, tuple(round(c * pulse) for c in self.FIRE), plate)
        if self.BLOW <= f < self.BLOW + 20:
            # The blast front, sweeping out and fading.
            grow = (f - self.BLOW) / 20
            tone = tuple(round(c * (1 - grow)) for c in self.FIRE)
            pygame.draw.circle(world, tone, chest.as_ints(), round(10 + 80 * grow), 2)


class LightDeluge(CutscenePlayer):
    """Every blade he has, out at once, and the light off them filling the screen until
    there is nothing in it but white."""

    length = 252
    OPEN = 54
    FLOOD = 150
    EDGE = (223, 230, 244)
    GLARE = (255, 250, 228)

    def camera(self, f):
        if f < self.OPEN:
            return self.u + Vec2(0, -18), 3
        return (self.u + self.v) * 0.5, 2

    def cue(self, f):
        fx = self.fx
        hit = self.chest(self.scene.target, self.v)
        if f == 1:
            self.shout(text.KARS_DELUGE_LINE, scale=2, life=46)
        if self.OPEN <= f < self.FLOOD and f % 6 == 0:
            spot = hit + Vec2(self.rng.randint(-22, 22), self.rng.randint(-20, 6))
            fx.add(vfx.Flash(spot, 10, self.EDGE, 6))
            if f % 18 == 0:
                self.world_words.add(sfx.BAKI, spot, "impact", 2, 26, 0.3, 2)
        if f == self.FLOOD:
            fx.add(vfx.Flash(hit, 90, self.GLARE, 20))
            fx.add(vfx.Ring(hit, self.GLARE, 6.0, 30, 4))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.DOGO, hit + Vec2(0, -16), "impact", 3, 48, 0.2, 2)
            self.flash, self.shake = 16, 20
        if f > self.FLOOD and f % 9 == 0:
            fx.add(vfx.Ring(hit, self.EDGE, 3.6, 24, 2))

    def negative(self, f):
        return self.FLOOD <= f < self.FLOOD + 4

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        self.body(world, user, self.u, "heavy", 2, right)
        self.victim(world, f)
        chest = self.chest(user, self.u)
        hit = self.chest(self.scene.target, self.v)
        if f < self.OPEN:
            return
        # Blades out of both arms, fanned at whoever is in front of him.
        blades = min(7, 1 + (f - self.OPEN) // 8)
        for i in range(blades):
            spread = (i - blades / 2) * 0.16
            toward = hit - chest
            if toward.length_sq() < 1:
                continue
            angle = toward.angle() + spread
            tip = chest + Vec2.from_angle(angle, min(toward.length() + 10, 120))
            vfx.draw_reach(world, chest, tip, self.EDGE, "blade", 2)


class BurnBlack(CutscenePlayer):
    """The lenses settle round him one by one, each catching the sun, and every beam
    bends onto the same spot until he goes up. Caesar says it as he dies, so he says it
    here: burn... black."""

    length = 264
    LENSES = 8
    PLACED = 96  # all of them are in the air by now
    IGNITE = 168
    BUBBLE = (196, 228, 244)
    BEAM = (255, 232, 150)
    FIRE = (255, 140, 50)

    def lens(self, i: int, f: int) -> Vec2:
        """Where lens `i` sits: it drifts into its place on the ring and stays."""
        hit = self.chest(self.scene.target, self.v)
        angle = math.tau * i / self.LENSES - f * 0.006
        placed = min(1.0, max(0.0, (f - 10 - i * 8) / 26))
        return hit + Vec2.from_angle(angle, 10 + 30 * placed)

    def camera(self, f):
        if f < 30:
            return self.u + Vec2(0, -18), 3  # his hands, blowing them
        return self.v + Vec2(0, -10), 2

    def cue(self, f):
        fx = self.fx
        hit = self.chest(self.scene.target, self.v)
        if f == 1:
            self.shout(text.BURN_BLACK_LINE, scale=2, life=50)
        if 10 <= f < self.PLACED and (f - 10) % 8 == 0:
            i = (f - 10) // 8
            if i < self.LENSES:
                fx.add(vfx.Ring(self.lens(i, f), self.BUBBLE, 1.4, 10, 1))
        if f == self.PLACED:
            self.world_words.menace(self.head(self.scene.target, self.v), 1)
        if self.PLACED < f < self.IGNITE and f % 10 == 0:
            fx.add(vfx.Flash(hit, 12, self.BEAM, 6))
        if f == self.IGNITE:
            fx.add(vfx.Flash(hit, 60, self.FIRE, 16))
            fx.add(vfx.Ring(hit, self.FIRE, 5.0, 28, 3))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.CRACKLE, hit + Vec2(0, -16), sfx.HAMON, 3, 50, 0.2, 2)
            self.flash, self.shake = 14, 18
        if f > self.IGNITE and f % 6 == 0:
            spit = Vec2(self.rng.uniform(-1.2, 1.2), self.rng.uniform(-1.6, -0.4))
            fx.add(vfx.Dust(hit, spit, 2, 20, self.FIRE))

    def negative(self, f):
        return self.IGNITE <= f < self.IGNITE + 3

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        self.body(world, user, self.u, "special", 2, right)
        self.victim(world, f)
        hit = self.chest(self.scene.target, self.v)
        for i in range(self.LENSES):
            if f < 10 + i * 8:
                continue
            spot = self.lens(i, f)
            pygame.draw.circle(world, OUTLINE, spot.as_ints(), 4)
            pygame.draw.circle(world, self.BUBBLE, spot.as_ints(), 3)
            world.set_at((round(spot.x) - 1, round(spot.y) - 1), (255, 255, 255))
            if f >= self.PLACED:
                # Every lens bends the sunlight onto the same point.
                width = 1 if f < self.IGNITE else 2
                color = self.BEAM if f < self.IGNITE else self.FIRE
                pygame.draw.line(world, color, spot.as_ints(), hit.as_ints(), width)
        if f >= self.IGNITE:
            blaze = min(1.0, (f - self.IGNITE) / 20)
            pygame.draw.circle(world, self.FIRE, hit.as_ints(), round(6 + 18 * blaze), 2)


class OverdriveBeat(CutscenePlayer):
    """The string was already there. It catches him, Joseph walks in with both pairs of
    clackers, breathes once, and finishes with four of them at the same time."""

    length = 276
    CATCH = 44
    BEAT = 86
    BREATHE = 180
    FINISH = 214
    STRING = (228, 220, 196)
    HAMON = (255, 228, 120)

    def camera(self, f):
        if f < self.CATCH:
            return self.v + Vec2(0, 6), 3  # the string at his ankles
        if f < self.FINISH:
            return (self.u + self.v) * 0.5, 2
        return self.v + Vec2(0, -12), 2

    def cue(self, f):
        fx = self.fx
        hit = self.chest(self.scene.target, self.v)
        if f == 1:
            self.shout(text.JOSEPH_TRICKS_LINE, scale=2, life=46)
        if f == self.CATCH:
            self.world_words.add(sfx.GA, self.v + Vec2(0, -6), "impact", 2, 30, 0.3, 2)
            self.shake = 5
        if self.BEAT <= f < self.BREATHE and f % 7 == 0:
            spot = hit + Vec2(self.rng.randint(-10, 10), self.rng.randint(-12, 8))
            fx.add(vfx.Flash(spot, 9, self.HAMON, 5))
            self.world_words.add(sfx.BAKI, spot, "impact", 2, 20, 0.35, 2)
        if f == self.BREATHE:
            self.shout(text.OVERDRIVE_BEAT_LINE, scale=2, life=40)
            fx.add(vfx.Ring(self.chest(self.scene.user, self.u), self.HAMON, 2.4, 18, 2))
        if f == self.FINISH:
            fx.add(vfx.Flash(hit, 54, self.HAMON, 14))
            fx.add(vfx.Ring(hit, self.HAMON, 5.0, 26, 3))
            fx.focus(hit, heavy=True)
            self.world_words.add(sfx.DOGO, hit + Vec2(0, -16), "impact", 3, 48, 0.2, 2)
            self.flash, self.shake = 14, 18

    def negative(self, f):
        return self.FINISH <= f < self.FINISH + 3

    def scene_draw(self, world, f):
        user, right = self.scene.user, self.side > 0
        anim = "pose" if self.BREATHE <= f < self.FINISH else "light"
        self.body(world, user, self.u, anim, 2, right)
        self.victim(world, f)
        # The string, drawn taut between his hand and the opponent's feet.
        hand = self.chest(user, self.u) + Vec2(self.side * 5, 2)
        ankles = self.v + Vec2(-self.side * 4, -2)
        pygame.draw.line(world, OUTLINE, hand.as_ints(), ankles.as_ints(), 3)
        pygame.draw.line(world, self.STRING, hand.as_ints(), ankles.as_ints(), 1)
        if self.BEAT <= f < self.FINISH:
            # Clackers swinging on their cords, a pair in each hand.
            hit = self.chest(self.scene.target, self.v)
            for i in range(2 if f < self.FINISH - 20 else 4):
                swing = math.sin(f * 0.5 + i * 1.7) * 7
                ball = hit + Vec2(swing, -8 + i * 5)
                pygame.draw.line(world, self.STRING, hand.as_ints(), ball.as_ints(), 1)
                pygame.draw.circle(world, OUTLINE, ball.as_ints(), 3)
                pygame.draw.circle(world, (210, 60, 70), ball.as_ints(), 2)
