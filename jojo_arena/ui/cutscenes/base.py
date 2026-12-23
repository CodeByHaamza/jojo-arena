"""What every cutscene shares: the player, its camera, its letterbox and its helpers."""

from __future__ import annotations

import random

import pygame

from jojo_arena.combat.cutscene import Cutscene
from jojo_arena.combat.match import Match
from jojo_arena.engine.effects import blit_shadow
from jojo_arena.engine.geometry import Vec2
from jojo_arena.engine.sprites import frame_index
from jojo_arena.ui import sfx, vfx

SCREEN = (480, 270)


OUTLINE = (23, 18, 31)


BARS = 22  # letterbox height


LIGHT = (255, 255, 255)


class CutscenePlayer:
    """What all cutscenes share: the camera, the words, the effects, the letterbox."""

    length = 1

    def __init__(self, view, match: Match, scene: Cutscene) -> None:
        self.view = view  # the FightView: stage renderer, fighter views and defs
        self.match = match
        self.scene = scene
        self.user = match.fighters[scene.user]
        self.target = match.fighters[scene.target]
        self.u = self.user.pos.copy()
        self.v = self.target.pos.copy()
        self.side = 1 if self.v.x >= self.u.x else -1  # +1: the user faces right
        self.world = pygame.Surface(SCREEN)
        self.world_words = sfx.SfxLayer(seed=scene.serial)
        self.words = sfx.SfxLayer(seed=scene.serial + 1)
        self.fx = vfx.EffectsLayer()
        self.rng = random.Random(scene.serial)
        self.center = (self.u + self.v) * 0.5
        self.zoom = 2
        self.flash = 0
        self.shake = 0
        self.frame = 0

    # Script hooks -----------------------------------------------------------------------

    def cue(self, f: int) -> None:
        """Called once per frame: start words and effects."""

    def camera(self, f: int) -> tuple[Vec2, int]:
        return (self.u + self.v) * 0.5, 2

    def negative(self, f: int) -> bool:
        return False

    def scene_draw(self, world: pygame.Surface, f: int) -> None:
        """Draw the characters and props of this frame on the world surface."""

    # Running ----------------------------------------------------------------------------

    def update(self, frame: int) -> None:
        while self.frame < frame:
            self.frame += 1
            self.cue(self.frame)
            self.world_words.update()
            self.words.update()
            self.fx.update()
            self.flash = max(0, self.flash - 1)
            self.shake = max(0, self.shake - 1)
            target, zoom = self.camera(self.frame)
            if zoom != self.zoom:
                self.center, self.zoom = target, zoom  # a cut
            else:
                self.center = self.center + (target - self.center) * 0.25

    def draw(self, surface: pygame.Surface) -> None:
        f = self.frame
        world = self.world
        renderer = self.view.renderer
        renderer.draw_background(world)
        renderer.draw_floor_details(world, self.match.arena)
        for obstacle in self.match.arena.obstacles:
            if not obstacle.broken:
                renderer.draw_obstacle(world, obstacle)
        self.scene_draw(world, f)
        self.fx.draw(world)
        self.world_words.draw(world)
        self._apply_camera(world, surface)
        if self.negative(f):
            negative = surface.copy()
            surface.fill(LIGHT)
            surface.blit(negative, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
        self.words.draw(surface)
        self._letterbox(surface, f)
        if self.flash:
            layer = pygame.Surface(SCREEN, pygame.SRCALPHA)
            layer.fill((255, 255, 255, min(255, 40 * self.flash)))
            surface.blit(layer, (0, 0))
        if self.shake:
            amplitude = 1 + min(3, self.shake // 4)
            surface.scroll(self.rng.randint(-amplitude, amplitude), self.rng.randint(-1, 1))

    def _apply_camera(self, world: pygame.Surface, surface: pygame.Surface) -> None:
        zoom = self.zoom
        width, height = SCREEN[0] // zoom, SCREEN[1] // zoom
        x = round(min(max(self.center.x - width / 2, 0), SCREEN[0] - width))
        y = round(min(max(self.center.y - height / 2, 0), SCREEN[1] - height))
        view = world.subsurface((x, y, width, height))
        if zoom == 1:
            surface.blit(view, (0, 0))
        else:
            surface.blit(pygame.transform.scale(view, SCREEN), (0, 0))

    def _letterbox(self, surface: pygame.Surface, f: int) -> None:
        grow = min(1.0, f / 8, (self.length - f) / 8)
        bar = round(BARS * max(0.0, grow))
        if bar:
            surface.fill((0, 0, 0), (0, 0, SCREEN[0], bar))
            surface.fill((0, 0, 0), (0, SCREEN[1] - bar, SCREEN[0], bar))

    # Drawing helpers ------------------------------------------------------------------

    def fighter_view(self, index: int):
        return self.view.fighter_views[index]

    def aura(self, index: int):
        return self.view.fighter_defs[index].aura

    def body(
        self,
        world: pygame.Surface,
        index: int,
        pos: Vec2,
        anim: str,
        frame: int,
        face_right: bool,
        lift: float = 0.0,
        stand: bool = False,
        alpha: int = 255,
        shadow: bool = True,
    ) -> None:
        """A fighter (or its Stand) at `pos` on the ground, `lift` px above it."""
        from jojo_arena.ui.fight_view import FighterView

        view = self.fighter_view(index)
        sprites = view.stand if stand and view.stand is not None else view.sprites
        if shadow and not stand:
            blit_shadow(world, (pos.x, pos.y), *view.shadow)
        name, spec = FighterView.resolve(sprites, anim)
        image = sprites.frame(name, "right", not face_right, min(frame, spec.frames - 1))
        if alpha != 255:
            image = image.copy()
            image.set_alpha(alpha)
        ax, ay = sprites.anchor
        if not face_right:
            ax = image.get_width() - 1 - ax
        world.blit(image, (round(pos.x) - ax, round(pos.y - lift) - ay))

    def idle_frame(self, index: int, f: int) -> int:
        spec = self.fighter_view(index).sprites.spec("idle")
        return frame_index(spec, f) if spec else 0

    def chest(self, index: int, pos: Vec2, stand: bool = False, lift: float = 0.0) -> Vec2:
        view = self.fighter_view(index)
        sprites = view.stand if stand and view.stand is not None else view.sprites
        return pos + Vec2(0, -sprites.chest - lift)

    def head(self, index: int, pos: Vec2, lift: float = 0.0) -> Vec2:
        return pos + Vec2(0, -self.fighter_view(index).height - lift - 6)

    def shout(self, text: str, f_pos: tuple[int, int] = (240, 52), scale: int = 3, life=50):
        style = sfx.shout_style(self.aura(self.scene.user))
        self.words.add(text, Vec2(*f_pos), style, scale, life, 0.1, 2)

    def caption(self, text: str, life: int = 40) -> None:
        self.words.add(text, Vec2(240, 135), "white", 2, life, 0.0, 0)

    def victim(self, world: pygame.Surface, f: int, pos: Vec2 | None = None) -> None:
        """The target, frozen in a hurt pose, trembling."""
        pos = pos or self.v
        jitter = Vec2(self.rng.choice((-1, 0, 1)), 0) if f % 4 < 2 else Vec2()
        self.body(world, self.scene.target, pos + jitter, "hurt", 0, self.side < 0)
