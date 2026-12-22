"""Procedural effects drawn over the fight: projectile shapes, stretching limbs and blades.

Everything is drawn with a few pixels of pygame primitives, in the style A palette
(dark outline, two or three tones, a highlight), oriented along its direction of travel.
"""

from __future__ import annotations

import math
import random

import pygame

from jojo_arena.engine.effects import blit_glow, blit_shadow, radial_glow
from jojo_arena.engine.geometry import Vec2
from jojo_arena.engine.sprites import shade

OUTLINE = (23, 18, 31)
STEEL = (214, 220, 234)
STEEL_DARK = (128, 136, 158)
GOLD = (232, 188, 74)
LEATHER = (110, 66, 42)
EMERALD = (38, 168, 92)
EMERALD_LIGHT = (126, 236, 160)
EMERALD_DARK = (18, 96, 58)


def _ints(v: Vec2) -> tuple[int, int]:
    return round(v.x), round(v.y)


WINE = (150, 20, 52)
HAIR = (40, 30, 52)
HAIR_SHEEN = (150, 120, 190)
CHAIN = (170, 170, 184)
CHAIN_DARK = (100, 100, 112)
HAMON_EDGE = (255, 220, 110)
SCARF = (168, 40, 58)
SCARF_LIGHT = (226, 96, 104)
VINE = (146, 84, 196)  # thorny vines: purple in the manga and the anime
VINE_LIGHT = (208, 156, 240)
TAR = (30, 26, 36)
TAR_SHEEN = (92, 84, 116)
MAGNET = (176, 96, 236)  # a body made a magnet: purple ripples round its feet
OUTLET, OUTLET_RIM = (232, 226, 186), (86, 128, 70)  # Bastet: a cream plate, a green rim
WATER = (86, 120, 156)  # a puddle of water on the floor
SAND = (206, 178, 120)  # sand thrown on the floor
SAND_DARK = (150, 124, 82)
WATER_SHEEN = (176, 206, 230)
BANDAGE = (206, 194, 168)  # Hanged Man's wrappings


def _side(d: Vec2) -> Vec2:
    return Vec2(-d.y, d.x)


def draw_projectile(
    surface: pygame.Surface, look: str, pos: Vec2, direction: Vec2, radius: float, aura
) -> None:
    """One projectile at `pos` (already lifted to chest height), pointing along `direction`."""
    d = direction.normalized() if direction.length_sq() else Vec2(1, 0)
    if look == "knife":
        _draw_knife(surface, pos, d)
    elif look == "gem":
        _draw_gem(surface, pos, d)
    elif look == "blade":
        _draw_blade(surface, pos, d)
    elif look == "wine":
        _draw_wine(surface, pos, d)
    elif look == "hat":
        _draw_hat(surface, pos, d)
    elif look == "clacker":
        _draw_clacker(surface, pos, d)
    elif look == "grenade":
        _draw_grenade(surface, pos)
    elif look == "bubble":
        _draw_bubble(surface, pos, radius)
    elif look == "bullet":
        _draw_bullet(surface, pos, d)
    elif look == "spark":
        _draw_spark(surface, pos, d)
    elif look == "jet":
        _draw_jet(surface, pos, d, aura)
    elif look == "wave":
        _draw_wave(surface, pos, d)
    elif look == "ray":
        _draw_ray(surface, pos, d)
    elif look == "critter":
        _draw_critter(surface, pos, d)
    elif look == "flesh":
        _draw_flesh(surface, pos, d)
    elif look == "ankh":
        _draw_ankh(surface, pos, d)
    elif look == "flame":
        _draw_flame(surface, pos, 1.0)
    elif look == "tar":
        _draw_tar_splash(surface, pos, radius)
    elif look == "eruption":
        draw_eruption(surface, pos, radius)
    elif look == "reflection":
        draw_reflection_stab(surface, pos, radius)
    elif look == "ice":
        _draw_ice_shard(surface, pos, d)
    elif look == "wire":
        _draw_wire(surface, pos, d)
    elif look == "bolt":
        _draw_bolt(surface, pos)
    elif look in ("live_wire", "outlet"):
        draw_discharge(surface, pos, radius)
    else:
        _draw_orb(surface, pos, radius, aura)


def _draw_orb(surface, pos: Vec2, radius: float, aura) -> None:
    r = round(radius)
    blit_glow(surface, radial_glow(r * 3, tuple(c // 2 for c in aura)), (pos.x, pos.y))
    center = _ints(pos)
    pygame.draw.circle(surface, OUTLINE, center, r + 1)
    pygame.draw.circle(surface, shade(aura, 40), center, r)
    pygame.draw.circle(surface, (255, 255, 255), center, max(1, r - 2))


def _draw_knife(surface, pos: Vec2, d: Vec2) -> None:
    """A throwing knife: steel blade, small gold guard, leather grip."""
    tip, guard, end = pos + d * 6, pos - d * 1, pos - d * 5
    side = _side(d)
    pygame.draw.line(surface, OUTLINE, _ints(tip + d), _ints(end - d), 4)
    pygame.draw.line(surface, OUTLINE, _ints(guard + side * 3), _ints(guard - side * 3), 3)
    pygame.draw.line(surface, STEEL_DARK, _ints(tip), _ints(guard), 2)
    pygame.draw.line(surface, STEEL, _ints(tip - side * 0.5), _ints(guard - side * 0.5), 1)
    pygame.draw.line(surface, LEATHER, _ints(guard), _ints(end), 2)
    pygame.draw.line(surface, GOLD, _ints(guard + side * 2), _ints(guard - side * 2), 1)
    surface.set_at(_ints(tip - d), (255, 255, 255))


def _draw_gem(surface, pos: Vec2, d: Vec2) -> None:
    """An emerald: a cut gem, long along its flight, with a bright facet and a glint."""
    blit_glow(surface, radial_glow(7, (16, 70, 34)), (pos.x, pos.y))
    side = _side(d)
    front, back = pos + d * 4.5, pos - d * 3.5
    left, right = pos + side * 2.6, pos - side * 2.6
    outline = [front + d, left + side, back - d, right - side]
    pygame.draw.polygon(surface, OUTLINE, [_ints(p) for p in outline])
    pygame.draw.polygon(surface, EMERALD, [_ints(p) for p in (front, left, back, right)])
    pygame.draw.polygon(surface, EMERALD_DARK, [_ints(p) for p in (pos, right, back)])
    pygame.draw.polygon(surface, EMERALD_LIGHT, [_ints(p) for p in (front, left, pos)])
    surface.set_at(_ints(pos + d * 2 + side), (235, 255, 240))


def draw_chain(surface: pygame.Surface, start: Vec2, end: Vec2, sag: float = 0.0) -> None:
    """A chain of iron links from `start` to `end`, sagging a little in the middle."""
    length = (end - start).length()
    if length < 1:
        return
    count = max(2, round(length / 4))
    for i in range(count + 1):
        t = i / count
        point = start + (end - start) * t + Vec2(0, math.sin(t * math.pi) * sag)
        x, y = _ints(point)
        if i % 2:
            pygame.draw.rect(surface, OUTLINE, (x - 2, y - 1, 4, 3))
            surface.fill(CHAIN_DARK, (x - 1, y, 2, 1))
        else:
            pygame.draw.rect(surface, OUTLINE, (x - 1, y - 2, 3, 4))
            surface.fill(CHAIN, (x, y - 1, 1, 2))


def _draw_hat(surface, pos: Vec2, d: Vec2) -> None:
    """Speedwagon's bowler, spinning flat, the blades in its brim catching the light."""
    spin = (pos.x + pos.y) * 0.35
    center = _ints(pos)
    pygame.draw.ellipse(surface, OUTLINE, (center[0] - 7, center[1] - 4, 15, 9))
    pygame.draw.ellipse(surface, (30, 28, 40), (center[0] - 6, center[1] - 3, 13, 7))
    pygame.draw.ellipse(surface, (60, 52, 90), (center[0] - 3, center[1] - 3, 7, 5))
    for k in range(3):
        angle = spin + k * math.tau / 3
        tip = pos + Vec2(math.cos(angle) * 7, math.sin(angle) * 4)
        surface.set_at(_ints(tip), (240, 240, 255))


def _draw_clacker(surface, pos: Vec2, d: Vec2) -> None:
    """Hamon clackers: two steel balls on a cord, whirling around their middle."""
    spin = (pos.x + pos.y) * 0.4
    arm = Vec2(math.cos(spin), math.sin(spin) * 0.6) * 5
    a, b = pos + arm, pos - arm
    blit_glow(surface, radial_glow(8, (80, 64, 12)), (pos.x, pos.y))
    pygame.draw.line(surface, OUTLINE, _ints(a), _ints(b), 3)
    pygame.draw.line(surface, HAMON_EDGE, _ints(a), _ints(b), 1)
    for ball in (a, b):
        pygame.draw.circle(surface, OUTLINE, _ints(ball), 3)
        pygame.draw.circle(surface, STEEL_DARK, _ints(ball), 2)
        surface.set_at(_ints(ball + Vec2(-1, -1)), STEEL)


GRENADE = (70, 96, 52)
GRENADE_DARK = (40, 58, 32)


def _draw_grenade(surface, pos: Vec2) -> None:
    """A pineapple grenade, pin pulled, rolling on the ground."""
    x, y = _ints(pos)
    pygame.draw.ellipse(surface, OUTLINE, (x - 4, y - 5, 9, 10))
    pygame.draw.ellipse(surface, GRENADE, (x - 3, y - 4, 7, 8))
    for row in (-2, 1):
        surface.fill(GRENADE_DARK, (x - 2, y + row, 5, 1))
    surface.fill(OUTLINE, (x - 1, y - 7, 3, 2))
    surface.fill(STEEL_DARK, (x, y - 7, 1, 1))
    surface.set_at((x - 1, y - 3), (150, 180, 120))


def _draw_bubble(surface, pos: Vec2, radius: float) -> None:
    """A soap bubble charged with Hamon: a thin iridescent ring with a bright glint."""
    r = max(3, round(radius))
    center = _ints(pos)
    blit_glow(surface, radial_glow(r + 4, (40, 34, 10)), (pos.x, pos.y))
    pygame.draw.circle(surface, (120, 200, 230), center, r, 1)
    hue = int(pos.x + pos.y) % 3
    tint = ((240, 150, 220), (150, 240, 200), (250, 230, 140))[hue]
    pygame.draw.arc(surface, tint, (center[0] - r, center[1] - r, 2 * r, 2 * r), 3.6, 5.6, 1)
    surface.set_at((center[0] - r // 2, center[1] - r // 2), (255, 255, 255))


def _draw_bullet(surface, pos: Vec2, d: Vec2) -> None:
    """A tommy gun bullet: a short bright streak."""
    head, tail = pos + d * 2, pos - d * 5
    pygame.draw.line(surface, (120, 90, 30), _ints(head), _ints(tail), 2)
    pygame.draw.line(surface, (255, 236, 160), _ints(head), _ints(pos), 1)


def draw_trail(surface: pygame.Surface, points: list[Vec2], color, bright=(255, 250, 225)) -> None:
    """The path a curving shot just flew: a ribbon that thins and fades behind it, so its
    loops and swerves read at a glance. `points` go from the oldest to the newest."""
    count = len(points)
    if count < 2:
        return
    for i in range(1, count):
        t = i / (count - 1)  # 0 at the tail, 1 at the head
        mix = tuple(round(c + (b - c) * t * t) for c, b in zip(color, bright, strict=True))
        faded = tuple(round(c * (0.35 + 0.65 * t)) for c in mix)
        width = 2 if t > 0.55 else 1
        pygame.draw.line(surface, faded, _ints(points[i - 1]), _ints(points[i]), width)
    head = points[-1]
    blit_glow(surface, radial_glow(6, tuple(c // 3 for c in color)), (head.x, head.y))


def _draw_spark(surface, pos: Vec2, d: Vec2) -> None:
    """A Hamon spark running along a thread: a short zigzag of light."""
    blit_glow(surface, radial_glow(7, (90, 70, 10)), (pos.x, pos.y))
    side = _side(d)
    points = [pos - d * 5, pos - d * 2 + side * 2, pos + d * 1 - side * 2, pos + d * 4]
    pygame.draw.lines(surface, (255, 236, 120), False, [_ints(p) for p in points], 1)
    surface.set_at(_ints(pos + d * 4), (255, 255, 255))


def _draw_ray(surface, pos: Vec2, d: Vec2) -> None:
    """Sunlight focused through a bubble: a long thin ray, white at the core, gold at
    the edges, with the light it spills on the floor."""
    blit_glow(surface, radial_glow(9, (96, 84, 20)), (pos.x, pos.y))
    head, tail = pos + d * 7, pos - d * 9
    pygame.draw.line(surface, (240, 208, 60), _ints(head), _ints(tail), 3)
    pygame.draw.line(surface, (255, 255, 255), _ints(head), _ints(pos - d * 5), 1)
    surface.set_at(_ints(head), (255, 255, 255))


def _draw_critter(surface, pos: Vec2, d: Vec2) -> None:
    """A small animal running at you: a body, two ears, and a tail curled over its back.

    Kars turns a hand into a flesh-eating squirrel; this is what the squirrel looks like
    from above, at six pixels."""
    side = _side(d)
    head = pos + d * 2.5
    body = [pos - d * 2 + side * 2, head + side * 1.4, head - side * 1.4, pos - d * 2 - side * 2]
    pygame.draw.polygon(surface, OUTLINE, [_ints(p + d * 0.6) for p in body])
    pygame.draw.polygon(surface, (142, 86, 46), [_ints(p) for p in body])
    for way in (1, -1):
        ear = head + side * way * 1.6 + d * 0.6
        surface.fill(OUTLINE, (round(ear.x), round(ear.y) - 1, 1, 1))
    surface.set_at(_ints(head + d * 0.5), (240, 220, 160))  # the teeth
    # The tail, curled back over the body.
    tail = [
        pos - d * 3,
        pos - d * 5 + side * 1.5,
        pos - d * 4.5 + side * 3.5,
        pos - d * 2 + side * 4,
    ]
    pygame.draw.lines(surface, OUTLINE, False, [_ints(p) for p in tail], 3)
    pygame.draw.lines(surface, (190, 134, 80), False, [_ints(p) for p in tail], 1)


def _draw_flesh(surface, pos: Vec2, d: Vec2) -> None:
    """A lump of a Pillar Man's flesh thrown at you (Santana's Meat Invade): a raw blob
    with a strand trailing behind it, back to the body it came from."""
    tail = pos - d * 7
    pygame.draw.line(surface, OUTLINE, _ints(pos), _ints(tail), 3)
    pygame.draw.line(surface, (196, 92, 96), _ints(pos), _ints(tail), 1)
    pygame.draw.circle(surface, OUTLINE, _ints(pos), 4)
    pygame.draw.circle(surface, (214, 128, 120), _ints(pos), 3)
    surface.set_at(_ints(pos - d + _side(d)), (150, 52, 62))
    surface.set_at(_ints(pos + d - _side(d)), (246, 196, 180))


def _draw_jet(surface, pos: Vec2, d: Vec2, aura) -> None:
    """A pressurized jet from the eyes: a long thin streak, white-hot in the core."""
    head, tail = pos + d * 5, pos - d * 10
    pygame.draw.line(surface, shade(aura, -40), _ints(head), _ints(tail), 2)
    pygame.draw.line(surface, (255, 255, 255), _ints(head), _ints(pos - d * 4), 1)


def _draw_wine(surface, pos: Vec2, d: Vec2) -> None:
    """A jet of wine made sharp as a blade by Hamon: a red streak with a golden edge."""
    blit_glow(surface, radial_glow(8, (90, 66, 10)), (pos.x, pos.y))
    head, tail = pos + d * 4, pos - d * 7
    pygame.draw.line(surface, OUTLINE, _ints(head + d), _ints(tail - d), 4)
    pygame.draw.line(surface, WINE, _ints(head), _ints(tail), 2)
    pygame.draw.line(surface, HAMON_EDGE, _ints(head), _ints(pos), 1)
    surface.set_at(_ints(head), (255, 255, 230))


def _draw_blade(surface, pos: Vec2, d: Vec2) -> None:
    """A rapier blade flying point first, with a silver glow."""
    blit_glow(surface, radial_glow(8, (60, 64, 80)), (pos.x, pos.y))
    tip, base = pos + d * 8, pos - d * 7
    pygame.draw.line(surface, OUTLINE, _ints(tip + d), _ints(base - d), 3)
    pygame.draw.line(surface, STEEL, _ints(tip), _ints(base), 1)
    surface.set_at(_ints(tip), (255, 255, 255))


def _draw_wave(surface: pygame.Surface, pos: Vec2, d: Vec2) -> None:
    """A crest of burning Hamon sweeping the floor: an arc bowed the way it travels,
    with two fainter ones trailing behind it so it reads as moving."""
    side = _side(d)

    def arc(center: Vec2, span: float, bow: float, color, width: int) -> None:
        points = []
        for step in range(-4, 5):
            t = step / 4
            points.append(_ints(center + side * (span * t) + d * (bow * (1 - t * t))))
        pygame.draw.lines(surface, OUTLINE, False, points, width + 2)
        pygame.draw.lines(surface, color, False, points, width)

    arc(pos - d * 7, 8.0, 3.0, (190, 70, 20), 1)  # the tail of the flame
    arc(pos - d * 3, 11.0, 4.0, (255, 140, 40), 2)
    arc(pos, 13.0, 5.0, HAMON_EDGE, 2)  # the crest itself
    blit_glow(surface, radial_glow(20, (130, 80, 16)), _ints(pos))


# Fire (Magician's Red) ----------------------------------------------------------------

FIRE_DARK = (176, 40, 22)
FIRE = (240, 112, 32)
FIRE_LIGHT = (255, 196, 72)
FIRE_CORE = (255, 246, 206)
ANKH_SHAPE = [
    ".###.",
    "##.##",
    "#...#",
    "##.##",
    ".###.",
    "#####",
    "..#..",
    "..#..",
    "..#..",
]


def _flicker(pos: Vec2) -> int:
    """A cheap, steady flicker from a position: flames in the same spot move the same."""
    return (round(pos.x) * 7 + round(pos.y) * 13) % 3


def draw_ankh_shape(surface: pygame.Surface, center: Vec2, color, scale: int = 1) -> None:
    """An ankh, upright, outlined: the loop, the crossbar and the stem."""
    width, height = len(ANKH_SHAPE[0]), len(ANKH_SHAPE)
    left = round(center.x) - (width * scale) // 2
    top = round(center.y) - (height * scale) // 2
    cells = [
        (x, y) for y, row in enumerate(ANKH_SHAPE) for x, cell in enumerate(row) if cell == "#"
    ]
    for x, y in cells:
        surface.fill(OUTLINE, (left + x * scale - 1, top + y * scale - 1, scale + 2, scale + 2))
    for x, y in cells:
        surface.fill(color, (left + x * scale, top + y * scale, scale, scale))


def _draw_ankh(surface, pos: Vec2, d: Vec2) -> None:
    """Crossfire Hurricane: a burning ankh, upright, flames streaming out behind it."""
    blit_glow(surface, radial_glow(16, (130, 50, 10)), (pos.x, pos.y))
    for i in range(1, 4):
        tail = pos - d * (4 + i * 4) + Vec2(0, (_flicker(pos) - 1) * i * 0.5)
        _draw_flame(surface, tail, 1.0 - i * 0.22)
    draw_ankh_shape(surface, pos, FIRE)
    surface.fill(FIRE_LIGHT, (round(pos.x) - 1, round(pos.y) - 3, 3, 1))
    surface.set_at((round(pos.x), round(pos.y) + 1), FIRE_CORE)


def _draw_flame(surface, pos: Vec2, size: float) -> None:
    """A tongue of flame, pointing up: dark red rim, orange body, a pale core."""
    if size <= 0.1:
        return
    lean = _flicker(pos) - 1
    height = 7 * size
    width = 3.2 * size
    base = pos + Vec2(0, height * 0.35)
    tip = pos + Vec2(lean * size, -height * 0.65)
    body = [base + Vec2(-width, 0), base + Vec2(width, 0), tip]
    pygame.draw.polygon(surface, OUTLINE, [_ints(p) for p in body], 0)
    pygame.draw.circle(surface, OUTLINE, _ints(base), round(width) + 1)
    pygame.draw.circle(surface, FIRE_DARK, _ints(base), round(width))
    inner = [base + Vec2(-width * 0.7, 0), base + Vec2(width * 0.7, 0), tip + Vec2(0, 2)]
    pygame.draw.polygon(surface, FIRE, [_ints(p) for p in inner])
    pygame.draw.circle(surface, FIRE_LIGHT, _ints(base + Vec2(0, -1)), max(1, round(width * 0.5)))
    surface.set_at(_ints(base + Vec2(0, -1)), FIRE_CORE)


def draw_eruption(surface: pygame.Surface, pos: Vec2, radius: float) -> None:
    """The Variation going off: a pillar of fire out of the floor, flames all round it."""
    foot = pos + Vec2(0, 8)
    blit_glow(surface, radial_glow(round(radius * 1.6), (150, 60, 12)), (foot.x, foot.y - 8))
    for i in range(6):
        angle = math.tau * i / 6
        spot = foot + Vec2(math.cos(angle) * radius * 0.7, math.sin(angle) * radius * 0.3)
        _draw_flame(surface, spot, 1.1)
    column = pygame.Rect(0, 0, max(6, round(radius * 0.7)), round(radius * 2.2))
    column.midbottom = _ints(foot)
    surface.fill(OUTLINE, column.inflate(2, 0))
    surface.fill(FIRE, column)
    surface.fill(FIRE_LIGHT, column.inflate(-column.w // 2, 0))
    _draw_flame(surface, Vec2(column.centerx, column.top), 1.6)


ICE, ICE_LIGHT, ICE_DARK = (176, 220, 244), (240, 252, 255), (96, 150, 196)
SAND, SAND_LIGHT, SAND_DARK = (214, 184, 120), (240, 218, 160), (160, 128, 76)


def _draw_ice_shard(surface, pos: Vec2, d: Vec2) -> None:
    """A shard of ice: a long sliver, pale, a glint at its point."""
    tip, tail = pos + d * 5, pos - d * 4
    side = _side(d)
    shape = [tip + d, pos + side * 2, tail - d, pos - side * 2]
    pygame.draw.polygon(surface, OUTLINE, [_ints(p) for p in shape])
    pygame.draw.polygon(
        surface, ICE, [_ints(p) for p in (tip, pos + side * 1.2, tail, pos - side * 1.2)]
    )
    surface.set_at(_ints(tip - d), ICE_LIGHT)


def draw_ice_spikes(surface: pygame.Surface, center: Vec2, radius: float, up: float) -> None:
    """Spikes of ice up out of the floor: `up` 0 to 1 as they rise."""
    rng = random.Random(round(center.x) * 13 + round(center.y))
    for _ in range(5):
        base = center + Vec2(rng.uniform(-radius, radius) * 0.8, rng.uniform(-radius, radius) * 0.4)
        tall = (8 + rng.uniform(0, 8)) * up
        if tall < 1:
            continue
        shape = [(base.x - 3, base.y), (base.x, base.y - tall), (base.x + 3, base.y)]
        pygame.draw.polygon(surface, OUTLINE, [(round(x), round(y)) for x, y in shape])
        inner = [(base.x - 2, base.y - 1), (base.x, base.y - tall + 1), (base.x + 2, base.y - 1)]
        pygame.draw.polygon(surface, ICE, [(round(x), round(y)) for x, y in inner])
        surface.set_at((round(base.x), round(base.y - tall + 2)), ICE_LIGHT)


def draw_icicle(surface: pygame.Surface, tip: Vec2, scale: float = 1.0) -> None:
    """A great icicle, point down, its tip at `tip`."""
    top = tip - Vec2(0, 18 * scale)
    shape = [(top.x - 5 * scale, top.y), (top.x + 5 * scale, top.y), (tip.x, tip.y)]
    pygame.draw.polygon(surface, OUTLINE, [(round(x), round(y)) for x, y in shape])
    inner = [(top.x - 3 * scale, top.y + 1), (top.x + 3 * scale, top.y + 1), (tip.x, tip.y - 2)]
    pygame.draw.polygon(surface, ICE, [(round(x), round(y)) for x, y in inner])
    pygame.draw.line(
        surface,
        ICE_LIGHT,
        (round(top.x - 1), round(top.y + 2)),
        (round(tip.x), round(tip.y - 4)),
        1,
    )


def draw_sand_dome(surface: pygame.Surface, center: Vec2, radius: float, tick: int) -> None:
    """A dome of sand closed over a body, grains running down its sides."""
    box = pygame.Rect(0, 0, round(radius * 2), round(radius * 1.6))
    box.midbottom = (round(center.x), round(center.y + 4))
    pygame.draw.ellipse(surface, OUTLINE, box.inflate(2, 2))
    pygame.draw.ellipse(surface, SAND, box)
    pygame.draw.ellipse(surface, SAND_LIGHT, box.inflate(-box.w // 2, -box.h // 2).move(-3, -4))
    rng = random.Random(tick // 3)
    for _ in range(6):
        x = box.left + rng.randint(2, box.w - 3)
        surface.set_at((x, box.top + rng.randint(2, box.h - 3)), SAND_DARK)


def _draw_wire(surface, pos: Vec2, d: Vec2) -> None:
    """A metal wire shot out: a thin steel line with a hook at its head."""
    head, tail = pos + d * 3, pos - d * 9
    pygame.draw.line(surface, OUTLINE, _ints(head), _ints(tail), 3)
    pygame.draw.line(surface, STEEL, _ints(head), _ints(tail), 1)
    hook = head + _side(d) * 2 - d
    pygame.draw.line(surface, STEEL, _ints(head), _ints(hook), 1)


def _draw_bolt(surface, pos: Vec2) -> None:
    """A nut or a bolt, flying."""
    x, y = _ints(pos)
    surface.fill(OUTLINE, (x - 2, y - 2, 4, 4))
    surface.fill(STEEL_DARK, (x - 1, y - 1, 2, 2))
    surface.set_at((x - 1, y - 1), STEEL)


def draw_discharge(surface: pygame.Surface, pos: Vec2, radius: float) -> None:
    """A current let loose on whoever touched it: a flash and arcs all round."""
    blit_glow(surface, radial_glow(round(radius * 1.4), (70, 60, 12)), (pos.x, pos.y))
    rng = random.Random(round(pos.x) * 31 + round(pos.y))
    for _ in range(5):
        point = pos
        for _step in range(3):
            nxt = point + Vec2(
                rng.uniform(-radius, radius) * 0.5, rng.uniform(-radius, radius) * 0.5
            )
            pygame.draw.line(surface, CURRENT[0], _ints(point), _ints(nxt), 1)
            point = nxt
    surface.set_at(_ints(pos), CURRENT[1])


def draw_outlet(surface: pygame.Surface, center: Vec2, tick: int) -> None:
    """Bastet, laid on the floor: an electrical outlet, a cream plate in a green frame, two
    slots and a mouth that look like a face, its cable trailing behind."""
    plate = pygame.Rect(0, 0, 11, 13)
    plate.center = _ints(center)
    pygame.draw.line(
        surface, OUTLINE, (plate.centerx, plate.bottom), (plate.centerx + 3, plate.bottom + 5), 3
    )
    pygame.draw.line(
        surface,
        (110, 150, 80),
        (plate.centerx, plate.bottom),
        (plate.centerx + 3, plate.bottom + 5),
        1,
    )
    surface.fill(OUTLINE, plate.inflate(2, 2))
    surface.fill(OUTLET_RIM, plate)
    face = plate.inflate(-4, -4)
    surface.fill(OUTLET, face)
    surface.fill(OUTLINE, (face.x + 1, face.y + 2, 1, 3))  # the two slots
    surface.fill(OUTLINE, (face.right - 2, face.y + 2, 1, 3))
    surface.fill(OUTLINE, (face.centerx - 1, face.bottom - 2, 3, 1))  # the mouth
    if (tick // 12) % 5 == 0:
        surface.set_at((face.centerx, face.y), (255, 244, 170))


def draw_power_line(surface: pygame.Surface, end: Vec2, reach: float, tick: int) -> None:
    """A power line cut down, hanging live: the cable comes down from above and its torn
    end spits sparks; round it, the pull it has on whoever comes near."""
    top = end + Vec2(-6, -70)
    sway = math.sin(tick * 0.1) * 2
    mid = (top + end) * 0.5 + Vec2(sway, 0)
    for a, b in ((top, mid), (mid, end)):
        pygame.draw.line(surface, OUTLINE, _ints(a), _ints(b), 3)
        pygame.draw.line(surface, (60, 60, 70), _ints(a), _ints(b), 1)
    if tick % 4 < 2:
        rng = random.Random(tick)
        for _ in range(3):
            spark = end + Vec2(rng.uniform(-5, 5), rng.uniform(-4, 4))
            pygame.draw.line(surface, CURRENT[0], _ints(end), _ints(spark), 1)
    ring = pygame.Rect(0, 0, round(reach * 2), round(reach))
    ring.center = _ints(end + Vec2(0, 8))
    if (tick // 8) % 2 == 0:
        pygame.draw.ellipse(surface, shade(CURRENT[0], -120), ring, 1)


def draw_magnetized(surface: pygame.Surface, center: Vec2, height: float, tick: int) -> None:
    """A body made a magnet: purple ripples running out from its feet."""
    for i in range(2):
        grow = ((tick + i * 12) % 24) / 24
        box = pygame.Rect(0, 0, round(10 + 14 * grow), round(4 + 6 * grow))
        box.center = _ints(center + Vec2(0, 2))
        pygame.draw.ellipse(surface, shade(MAGNET, round(-90 * grow)), box, 1)


def draw_water_puddle(surface: pygame.Surface, center: Vec2, radius: float, tick: int) -> None:
    """A puddle of water from a burst bottle: flat and grey-blue, the light trembling on
    it; now and then a shape that is not there passes across the reflection."""
    box = pygame.Rect(0, 0, round(radius * 2), max(4, round(radius * 1.0)))
    box.center = (round(center.x), round(center.y))
    pygame.draw.ellipse(surface, OUTLINE, box.inflate(2, 2))
    pygame.draw.ellipse(surface, WATER, box)
    shine = pygame.Rect(0, 0, max(3, round(radius * 0.8)), 1)
    shine.center = (round(center.x + math.sin(tick * 0.09) * 2), round(center.y - box.height * 0.2))
    pygame.draw.ellipse(surface, WATER_SHEEN, shine)
    if (tick // 30) % 4 == 0:
        # Something in the reflection, and nothing above it.
        x = round(center.x + math.sin(tick * 0.2) * radius * 0.4)
        surface.fill(BANDAGE, (x, round(center.y) - 1, 1, 3))


def draw_reflection_stab(surface: pygame.Surface, pos: Vec2, radius: float) -> None:
    """Hanged Man out of the reflection: a wrapped forearm and the blade on its wrist,
    thrust up out of the water."""
    foot = pos + Vec2(0, 8)
    for i in range(5):  # the splash
        out = Vec2.from_angle(i * math.tau / 5 + 0.3, radius * 0.6)
        drop = (round(foot.x + out.x), round(foot.y + out.y * 0.4))
        pygame.draw.circle(surface, OUTLINE, drop, 2)
        surface.set_at(drop, WATER_SHEEN)
    arm = pygame.Rect(0, 0, 4, round(radius * 1.1))
    arm.midbottom = _ints(foot)
    surface.fill(OUTLINE, arm.inflate(2, 2))
    surface.fill(BANDAGE, arm)
    for y in range(arm.top + 1, arm.bottom, 3):
        surface.fill(shade(BANDAGE, -40), (arm.x, y, arm.w, 1))
    tip = (arm.centerx + 2, arm.top - round(radius * 1.1))
    pygame.draw.line(surface, OUTLINE, (arm.centerx + 2, arm.top), tip, 3)
    pygame.draw.line(surface, STEEL, (arm.centerx + 2, arm.top), tip, 1)


def draw_tar_puddle(surface: pygame.Surface, center: Vec2, radius: float, tick: int) -> None:
    """A puddle of coal tar spilled on the floor: black, flat, a slow sheen across it."""
    box = pygame.Rect(0, 0, round(radius * 2), max(4, round(radius * 1.1)))
    box.center = (round(center.x), round(center.y))
    pygame.draw.ellipse(surface, OUTLINE, box.inflate(2, 2))
    pygame.draw.ellipse(surface, TAR, box)
    # The sheen slides from one end to the other and comes back.
    slide = math.sin(tick * 0.04) * radius * 0.45
    shine = pygame.Rect(0, 0, max(3, round(radius * 0.7)), 2)
    shine.center = (round(center.x + slide), round(center.y - box.height * 0.18))
    pygame.draw.ellipse(surface, TAR_SHEEN, shine)
    for dx, dy in ((-0.9, 0.5), (0.95, 0.35)):  # two drops that ran off
        drop = (round(center.x + dx * radius), round(center.y + dy * radius * 0.55))
        pygame.draw.circle(surface, OUTLINE, drop, 2)
        surface.set_at(drop, TAR)


def _draw_tar_splash(surface: pygame.Surface, pos: Vec2, radius: float) -> None:
    """Someone going down in the tar: black drops thrown up all round."""
    for i in range(6):
        out = Vec2.from_angle(i * math.tau / 6 + 0.4, radius * 0.6)
        drop = (round(pos.x + out.x), round(pos.y + 8 + out.y * 0.5))
        pygame.draw.circle(surface, OUTLINE, drop, 2)
        surface.set_at(drop, TAR_SHEEN)


def draw_floor_ankh(surface: pygame.Surface, center: Vec2, tick: int, color) -> None:
    """A Variation ankh waiting on the floor: drawn into the ground, smouldering."""
    glow = 60 + round(30 * math.sin(tick * 0.15))
    blit_glow(surface, radial_glow(9, (glow, glow // 3, 6)), (center.x, center.y))
    draw_ankh_shape(surface, center, shade(color, -60))
    if (tick // 8) % 3 == 0:
        surface.set_at((round(center.x), round(center.y) - 2), FIRE_LIGHT)


def draw_fire_rope(surface: pygame.Surface, start: Vec2, tip: Vec2, tick: int) -> None:
    """Red Bind: two ropes of flame twisted round each other, out to `tip`."""
    if (tip - start).length_sq() < 1:
        return
    d = (tip - start).normalized()
    side = _side(d)
    length = (tip - start).length()
    steps = max(3, round(length / 3))
    for strand in (0.0, math.pi):
        line = []
        for i in range(steps + 1):
            t = i / steps
            twist = math.sin(t * length / 5 + strand + tick * 0.4) * 2.2
            line.append(_ints(start + (tip - start) * t + side * twist))
        pygame.draw.lines(surface, OUTLINE, False, line, 4)
        pygame.draw.lines(surface, FIRE, False, line, 2)
        pygame.draw.lines(surface, FIRE_LIGHT, False, line[::2], 1)
    blit_glow(surface, radial_glow(10, (150, 60, 12)), _ints(tip))
    _draw_flame(surface, tip, 1.2)


def draw_flame_burst(surface: pygame.Surface, center: Vec2, radius: float, tick: int) -> None:
    """Flames bursting out of a body on every side (I'll burn you to cinders)."""
    blit_glow(surface, radial_glow(round(radius * 1.4), (160, 70, 14)), _ints(center))
    count = 10
    for i in range(count):
        angle = math.tau * i / count + tick * 0.08
        spot = center + Vec2(math.cos(angle) * radius * 0.8, math.sin(angle) * radius * 0.55)
        _draw_flame(surface, spot, 1.0 + 0.3 * ((i + tick // 3) % 2))


def draw_water_shell(surface: pygame.Surface, center: Vec2, radius: float, tick: int) -> None:
    """Water wrapped all round a body: a turning ring of it, drops thrown off its rim."""
    for ring in range(2):
        box = pygame.Rect(0, 0, round(radius * 2 - ring * 6), round(radius * 1.2 - ring * 4))
        box.center = _ints(center)
        pygame.draw.ellipse(surface, OUTLINE, box.inflate(2, 2), 3)
        pygame.draw.ellipse(surface, WATER_SHEEN if ring == 0 else WATER, box, 1)
    for i in range(8):
        angle = math.tau * i / 8 + tick * 0.12
        drop = center + Vec2(math.cos(angle) * radius, math.sin(angle) * radius * 0.6)
        pygame.draw.circle(surface, OUTLINE, _ints(drop), 2)
        surface.set_at(_ints(drop), WATER_SHEEN)


def draw_water_stand(surface: pygame.Surface, spot: Vec2, tick: int) -> None:
    """A Stand made of water, steered far from its user: a moving pool on the floor, and
    the tentacle that rears out of it, a clawed hand at its end."""
    draw_water_puddle(surface, spot + Vec2(0, 4), 9, tick)
    sway = math.sin(tick * 0.15) * 2
    points = [
        spot + Vec2(0, 3),
        spot + Vec2(sway, -6),
        spot + Vec2(-sway, -14),
        spot + Vec2(sway * 0.5, -20),
    ]
    pygame.draw.lines(surface, OUTLINE, False, [_ints(p) for p in points], 4)
    pygame.draw.lines(surface, WATER, False, [_ints(p) for p in points], 2)
    hand = points[-1]
    for dx in (-2, 0, 2):  # the claws
        pygame.draw.line(surface, WATER_SHEEN, _ints(hand), _ints(hand + Vec2(dx, -3)), 1)


def draw_dust(surface: pygame.Surface, center: Vec2, radius: float, fade: float, seed: int):
    """Sand scattered on the floor: grains thrown in a ragged patch, thinning as it ages."""
    rng = random.Random(seed)
    count = round(46 * max(0.15, fade))
    for _ in range(count):
        angle = rng.uniform(0, math.tau)
        dist = radius * math.sqrt(rng.random())
        x = round(center.x + math.cos(angle) * dist)
        y = round(center.y + math.sin(angle) * dist * 0.55)
        surface.set_at((x, y), SAND if rng.random() < 0.7 else SAND_DARK)


def _rain_drops(center: Vec2, radius: float, fade: float, seed: int, count: int):
    """Where the drops of a patch of rain land, each with its own beat: (x, y, period,
    offset). Fewer as the rain thins out."""
    rng = random.Random(seed)
    for _ in range(round(count * max(0.2, fade))):
        angle = rng.uniform(0, math.tau)
        dist = radius * math.sqrt(rng.random())
        period = 10 + rng.randrange(8)
        x = center.x + math.cos(angle) * dist
        y = center.y + math.sin(angle) * dist * 0.55
        yield x, y, period, rng.randrange(period)


def draw_rain_floor(
    surface: pygame.Surface, center: Vec2, radius: float, fade: float, tick: int, seed: int
) -> None:
    """Rain on the floor: the ground darkened where it is wet, and rings widening where
    the drops land."""
    wet = pygame.Surface((round(radius * 2), round(radius * 1.1)), pygame.SRCALPHA)
    pygame.draw.ellipse(wet, (40, 60, 96, round(60 * max(0.2, fade))), wet.get_rect())
    surface.blit(wet, wet.get_rect(center=_ints(center)))
    for x, y, period, offset in _rain_drops(center, radius, fade, seed, 16):
        grow = ((tick + offset) % period) / period
        box = pygame.Rect(0, 0, round(2 + 6 * grow), round(1 + 3 * grow))
        box.center = (round(x), round(y))
        pygame.draw.ellipse(surface, WATER_SHEEN if grow < 0.5 else WATER, box, 1)


def draw_rain(
    surface: pygame.Surface, center: Vec2, radius: float, fade: float, tick: int, seed: int
) -> None:
    """Rain falling over a patch of floor: short slanted streaks, drawn over the fighters
    standing in it."""
    for x, y, period, offset in _rain_drops(center, radius, fade, seed + 1, 30):
        fall = 1.0 - ((tick + offset) % period) / period
        top = y - 44 * fall
        tail, head = (round(x - 1), round(top - 4)), (round(x), round(top))
        pygame.draw.line(surface, WATER, tail, head)
        surface.set_at(head, WATER_SHEEN)


def draw_churning(surface: pygame.Surface, spot: Vec2, warning: float, tick: int) -> None:
    """The floor where something in the water has heard you: wet rings widening on the
    sand and drops thrown up, faster as the blow comes."""
    for k in range(3):
        grow = ((tick * (1 + warning) + k * 9) % 27) / 27
        box = pygame.Rect(0, 0, round(8 + 22 * grow), round(4 + 9 * grow))
        box.center = _ints(spot + Vec2(0, 3))
        pygame.draw.ellipse(surface, WATER if grow < 0.6 else WATER_SHEEN, box, 1)
    for i in range(round(2 + 4 * warning)):
        angle = math.tau * i / 6 + tick * 0.3
        lift = 3 + ((tick + i * 5) % 7) * warning
        drop = spot + Vec2(math.cos(angle) * 7, math.sin(angle) * 3 - lift)
        pygame.draw.circle(surface, OUTLINE, _ints(drop), 2)
        surface.set_at(_ints(drop), WATER_SHEEN)


def draw_water_lash(
    surface: pygame.Surface, start: Vec2, end: Vec2, fade: float, tick: int
) -> None:
    """A Stand of water lashing out of its pool: a tentacle of water that arches from
    the pool to where it heard someone, and the clawed hand at its end that cuts."""
    if (end - start).length_sq() < 1:
        return
    side = _side((end - start).normalized())
    length = (end - start).length()
    steps = max(4, round(length / 4))
    arch = min(26.0, length * 0.3) * fade
    points = []
    for i in range(steps + 1):
        t = i / steps
        wave = math.sin(t * 9 + tick * 0.6) * 1.6
        points.append(
            _ints(start + (end - start) * t + Vec2(0, -arch * math.sin(t * math.pi)) + side * wave)
        )
    width = max(2, round(4 * fade))
    pygame.draw.lines(surface, OUTLINE, False, points, width + 2)
    pygame.draw.lines(surface, WATER, False, points, width)
    pygame.draw.lines(surface, WATER_SHEEN, False, points[::3], 1)
    hand = end + Vec2(0, -6)
    pygame.draw.circle(surface, OUTLINE, _ints(hand), 4)
    pygame.draw.circle(surface, WATER, _ints(hand), 3)
    for dx in (-3, 0, 3):  # the claws, raked down through the target
        tip = hand + Vec2(dx, 8)
        pygame.draw.line(surface, OUTLINE, _ints(hand + Vec2(dx * 0.5, 0)), _ints(tip), 3)
        pygame.draw.line(surface, WATER_SHEEN, _ints(hand + Vec2(dx * 0.5, 0)), _ints(tip), 1)
    for i in range(5):  # the splash where it lands
        out = Vec2.from_angle(i * math.tau / 5 + tick * 0.2, 9 * (1.2 - fade))
        drop = end + Vec2(out.x, out.y * 0.5 + 2)
        pygame.draw.circle(surface, OUTLINE, _ints(drop), 2)
        surface.set_at(_ints(drop), WATER_SHEEN)


def draw_body_ablaze(
    surface: pygame.Surface, foot: Vec2, height: float, tick: int, seed: int
) -> None:
    """Someone on fire: tongues of flame licking up the body, a few at a time."""
    blit_glow(surface, radial_glow(14, (90, 34, 8)), (foot.x, foot.y - height * 0.45))
    for i in range(4):
        phase = (tick // 4 + i * 4 + seed) % 12
        if phase > 9:
            continue
        x = ((i * 37 + seed * 11) % 11) - 5
        y = height * (0.15 + 0.2 * i) + phase * 0.7
        _draw_flame(surface, foot + Vec2(x, -y), 1.25 - phase * 0.07)


def draw_stone_mask(surface: pygame.Surface, center: Vec2, scale: float, stone=None) -> None:
    """A stone mask seen face on, the Red Stone set in its brow: the thing that turns a
    Pillar Man into the other thing. `scale` 0 to 1 grows it into place."""
    if scale <= 0:
        return
    stone = stone or (210, 204, 186)
    w, h = round(9 * scale), round(12 * scale)
    if w < 2 or h < 3:
        return
    cx, cy = round(center.x), round(center.y)
    face = pygame.Rect(cx - w // 2, cy - h // 2, w, h)
    pygame.draw.ellipse(surface, OUTLINE, face.inflate(2, 2))
    pygame.draw.ellipse(surface, stone, face)
    if h >= 8:
        # The eye holes, and the Red Stone of Aja above them.
        for dx in (-w // 4, w // 4):
            surface.fill(OUTLINE, (cx + dx - 1, cy - h // 6, 2, 2))
        surface.fill((23, 18, 31), (cx - 1, face.y + 1, 3, 3))
        surface.fill((226, 60, 70), (cx, face.y + 2, 1, 1))
    blit_glow(surface, radial_glow(round(16 * scale), (120, 96, 40)), (cx, cy))


def draw_reach(
    surface: pygame.Surface, start: Vec2, tip: Vec2, color, kind: str = "limb", width: int = 2
) -> None:
    """Something stretching from `start` to `tip`: a finger, a tentacle, a rapier.

    `kind` is "limb" (rounded, the user's color), "tentacle" (wavy) or "blade" (steel).
    """
    if (tip - start).length_sq() < 1:
        return
    if kind == "blade_hair":
        # Hair riding along the blade: two strands fanned either side of the steel, in
        # the violet sheen so they read against a dark floor, then the blade over them.
        d = (tip - start).normalized()
        side = _side(d)
        length = (tip - start).length()
        steps = max(3, round(length / 3))
        for strand in (-3.4, 3.4):
            points = []
            for i in range(steps + 1):
                t = i / steps
                wave = math.sin(t * 7 + strand) * 2.2 * (1 - t * 0.4)
                spread = strand * (1 - t * 0.55) + wave
                points.append(_ints(start + (tip - start) * t + side * spread))
            pygame.draw.lines(surface, OUTLINE, False, points, 3)
            pygame.draw.lines(surface, HAIR_SHEEN, False, points, 1)
        draw_reach(surface, start, tip, color, "blade", width)
        return
    if kind == "hair":
        # A lock of hair: three thin wavy strands, black with a violet sheen.
        d = (tip - start).normalized()
        side = _side(d)
        length = (tip - start).length()
        for strand in (-1.5, 0.0, 1.5):
            points = []
            steps = max(3, round(length / 3))
            for i in range(steps + 1):
                t = i / steps
                wave = math.sin(t * 9 + strand * 2) * 1.6 * (1 - t * 0.5)
                points.append(_ints(start + (tip - start) * t + side * (strand + wave)))
            pygame.draw.lines(surface, OUTLINE, False, points, 3)
            pygame.draw.lines(surface, HAIR, False, points, 1)
        surface.set_at(_ints(tip), HAIR_SHEEN)
        return
    if kind == "chain":
        draw_chain(surface, start, tip)
        return
    if kind == "vine":
        # A thorny vine: it winds a little on its way, a thorn now on one side, now on
        # the other. Purple whoever throws it: the colour is the vine's, not the user's.
        d = (tip - start).normalized()
        side = _side(d)
        length = (tip - start).length()
        steps = max(3, round(length / 3))
        points = []
        for i in range(steps + 1):
            t = i / steps
            wave = math.sin(t * length / 6) * 1.8 * min(1.0, 4 * t * (1 - t) + 0.2)
            points.append(start + (tip - start) * t + side * wave)
        ints = [_ints(p) for p in points]
        pygame.draw.lines(surface, OUTLINE, False, ints, width + 2)
        pygame.draw.lines(surface, VINE, False, ints, width)
        pygame.draw.lines(surface, VINE_LIGHT, False, ints[: len(ints) * 2 // 3], 1)
        for i in range(2, steps, 3):
            out = side * (2.6 if (i // 3) % 2 else -2.6)
            pygame.draw.line(surface, OUTLINE, _ints(points[i]), _ints(points[i] + out * 1.3), 1)
            surface.set_at(_ints(points[i] + out), VINE_LIGHT)
        return
    if kind == "lens":
        # A bubble held up as a lens: sunlight focused through it into one hot ray.
        d = (tip - start).normalized()
        lens = start + d * 6
        pygame.draw.line(surface, (255, 200, 80), _ints(lens), _ints(tip), width + 1)
        pygame.draw.line(surface, (255, 255, 230), _ints(lens), _ints(tip), 1)
        _draw_bubble(surface, lens, 4)
        blit_glow(surface, radial_glow(8 + 2 * width, (120, 90, 20)), _ints(tip))
        return
    if kind in ("scarf", "scarf_spear"):
        # Lisa Lisa's scarf: a red ribbon rippling with Hamon, or held stiff as a spear.
        d = (tip - start).normalized()
        side = _side(d)
        length = (tip - start).length()
        steps = max(3, round(length / 3))
        points = []
        for i in range(steps + 1):
            t = i / steps
            wave = 0.0 if kind == "scarf_spear" else math.sin(t * 10 - length * 0.2) * 2.2 * t
            points.append(_ints(start + (tip - start) * t + side * wave))
        pygame.draw.lines(surface, OUTLINE, False, points, width + 2)
        pygame.draw.lines(surface, SCARF, False, points, width)
        pygame.draw.lines(surface, SCARF_LIGHT, False, points[: len(points) * 2 // 3], 1)
        if kind == "scarf_spear":
            head = [tip + d * 4, tip + side * 3, tip - side * 3]
            pygame.draw.polygon(surface, OUTLINE, [_ints(q) for q in head])
            pygame.draw.polygon(
                surface,
                HAMON_EDGE,
                [_ints(q) for q in (tip + d * 3, tip + side * 2, tip - side * 2)],
            )
        blit_glow(surface, radial_glow(7, (90, 70, 10)), _ints(tip))
        return
    if kind == "beam":
        # Two jets, one from each eye, white hot in the core.
        d = (tip - start).normalized()
        side = _side(d) * 1.5
        for offset in (side, side * -1):
            a, b = start + offset, tip + offset
            pygame.draw.line(surface, shade(color, -40), _ints(a), _ints(b), width + 1)
            pygame.draw.line(surface, (255, 255, 255), _ints(a), _ints(b), 1)
        blit_glow(surface, radial_glow(6 + 2 * width, tuple(c // 2 for c in color)), _ints(tip))
        return
    if kind == "blade":
        pygame.draw.line(surface, OUTLINE, _ints(start), _ints(tip), 3)
        pygame.draw.line(surface, STEEL, _ints(start), _ints(tip), 1)
        surface.set_at(_ints(tip), (255, 255, 255))
        return
    points = [start]
    steps = max(2, round((tip - start).length() / 4))
    side = _side((tip - start).normalized())
    for i in range(1, steps):
        t = i / steps
        wave = side * (1.6 if kind == "tentacle" and i % 2 else 0)
        points.append(start + (tip - start) * t + wave)
    points.append(tip)
    ints = [_ints(p) for p in points]
    pygame.draw.lines(surface, OUTLINE, False, ints, width + 2)
    pygame.draw.lines(surface, color, False, ints, width)
    pygame.draw.lines(surface, shade(color, 50), False, ints[:-1], 1)
    pygame.draw.circle(surface, OUTLINE, _ints(tip), width + 1)
    pygame.draw.circle(surface, shade(color, 30), _ints(tip), width)


# Short-lived effects ------------------------------------------------------------------


class Effect:
    """Something drawn for `life` frames, then gone."""

    def __init__(self, life: int) -> None:
        self.age = 0
        self.life = life

    @property
    def done(self) -> bool:
        return self.age >= self.life

    @property
    def fade(self) -> float:
        return 1 - self.age / self.life

    def update(self) -> None:
        self.age += 1

    def draw(self, surface: pygame.Surface) -> None:
        raise NotImplementedError


class Ring(Effect):
    """A shockwave: a ring of light sweeping out (added light, so it glows)."""

    def __init__(self, center: Vec2, color, speed: float, life: int, width: int = 2) -> None:
        super().__init__(life)
        self.center, self.color, self.speed, self.width = center, color, speed, width

    def draw(self, surface: pygame.Surface) -> None:
        radius = round(4 + self.age * self.speed)
        size = radius * 2 + 4
        layer = pygame.Surface((size, size))
        color = tuple(round(c * self.fade) for c in self.color)
        pygame.draw.circle(layer, color, (size // 2, size // 2), radius, self.width)
        x, y = _ints(self.center)
        surface.blit(layer, (x - size // 2, y - size // 2), special_flags=pygame.BLEND_ADD)


class Dust(Effect):
    """A puff of dust kicked up from the ground."""

    def __init__(
        self, pos: Vec2, velocity: Vec2, size: float, life: int = 18, color=(176, 166, 150)
    ) -> None:
        super().__init__(life)
        self.pos, self.velocity, self.size, self.color = pos, velocity, size, color

    def update(self) -> None:
        super().update()
        self.pos = self.pos + self.velocity
        self.velocity = self.velocity * 0.85

    def draw(self, surface: pygame.Surface) -> None:
        radius = max(1, round(self.size * (0.6 + self.age / self.life)))
        layer = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(
            layer, (*self.color, round(150 * self.fade)), (radius + 1, radius + 1), radius
        )
        x, y = _ints(self.pos)
        surface.blit(layer, (x - radius - 1, y - radius - 1))


class FocusLines(Effect):
    """Manga impact lines converging on a hit."""

    def __init__(self, center: Vec2, inner: float, outer: float, count: int, seed: int) -> None:
        super().__init__(6)
        self.center, self.inner, self.outer = center, inner, outer
        rng = random.Random(seed)
        self.angles = [rng.uniform(0, 6.283) for _ in range(count)]
        self.lengths = [rng.uniform(0.6, 1.0) for _ in range(count)]

    def draw(self, surface: pygame.Surface) -> None:
        grow = 1 + self.age * 0.15
        for angle, length in zip(self.angles, self.lengths, strict=True):
            d = Vec2.from_angle(angle)
            a = self.center + d * (self.inner * grow)
            b = self.center + d * (self.inner + (self.outer - self.inner) * length) * grow
            pygame.draw.line(surface, OUTLINE, _ints(a), _ints(b), 3)
            pygame.draw.line(surface, (255, 252, 236), _ints(a), _ints(b), 1)


class Flash(Effect):
    """A burst of white light on the point of impact."""

    def __init__(self, center: Vec2, radius: int, color=(255, 255, 255), life: int = 4) -> None:
        super().__init__(life)
        self.center, self.radius, self.color = center, radius, color

    def draw(self, surface: pygame.Surface) -> None:
        color = tuple(round(c * self.fade) for c in self.color)
        blit_glow(surface, radial_glow(self.radius, color, falloff=1.2), self.center)


class SpeedLines(Effect):
    """A few streaks behind something moving fast."""

    def __init__(self, pos: Vec2, direction: Vec2, color=(230, 226, 240), life: int = 8) -> None:
        super().__init__(life)
        self.pos, self.direction, self.color = pos, direction.normalized(), color

    def draw(self, surface: pygame.Surface) -> None:
        side = _side(self.direction)
        color = tuple(round(c * self.fade) for c in self.color)
        for i, (offset, length) in enumerate(((-6, 14), (-1, 20), (4, 12), (9, 16))):
            start = self.pos + side * offset - self.direction * (4 + i * 2 + self.age * 2)
            end = start - self.direction * length
            pygame.draw.line(surface, color, _ints(start), _ints(end), 1)


# Explosions: a fireball, its smoke, the pieces it throws and the sparks that rain back.

FIRE_CORE = (255, 246, 214)
FIRE_HOT = (255, 196, 80)
FIRE_DEEP = (230, 92, 30)
SMOKE = (58, 50, 54)


class Fireball(Effect):
    """The ball of fire itself: a few lumps of added light that swell, then cool from
    white to orange to red as they fade."""

    def __init__(self, center: Vec2, size: float, seed: int, life: int = 22) -> None:
        super().__init__(life)
        self.center, self.size = center, size
        rng = random.Random(seed)
        self.lumps = [
            (Vec2.from_angle(rng.uniform(0, 6.283), rng.uniform(0.2, 0.6)), rng.uniform(0.5, 0.8))
            for _ in range(5)
        ]

    def draw(self, surface: pygame.Surface) -> None:
        t = self.age / self.life
        grow = min(1.0, 0.35 + t * 2.2)
        heat = 1 - t
        for color, scale in ((FIRE_DEEP, 1.0), (FIRE_HOT, 0.7), (FIRE_CORE, 0.4)):
            if scale < 1.0 and heat < 1.2 - scale:
                continue  # the white core goes first, then the yellow
            tone = tuple(round(c * min(1.0, heat * 1.6)) for c in color)
            for offset, lump in self.lumps:
                radius = max(2, round(self.size * grow * lump * scale))
                at = self.center + offset * (self.size * grow) + Vec2(0, -self.age * 0.6)
                blit_glow(surface, radial_glow(radius, tone, falloff=0.8), at)


class Smoke(Effect):
    """A puff of dark smoke that swells and drifts up out of a blast."""

    def __init__(self, pos: Vec2, velocity: Vec2, size: float, life: int = 46) -> None:
        super().__init__(life)
        self.pos, self.velocity, self.size = pos, velocity, size

    def update(self) -> None:
        super().update()
        self.pos = self.pos + self.velocity
        self.velocity = Vec2(self.velocity.x * 0.92, self.velocity.y * 0.95 - 0.04)

    def draw(self, surface: pygame.Surface) -> None:
        radius = max(2, round(self.size * (0.5 + self.age / self.life)))
        layer = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
        alpha = round(170 * min(1.0, self.fade * 1.5))
        pygame.draw.circle(layer, (*SMOKE, alpha), (radius + 1, radius + 1), radius)
        pygame.draw.circle(
            layer, (96, 86, 88, alpha // 2), (radius, radius - radius // 3), max(1, radius // 2)
        )
        x, y = _ints(self.pos)
        surface.blit(layer, (x - radius - 1, y - radius - 1))


class Debris(Effect):
    """A chunk thrown by a blast: it flies up, falls back with its shadow under it,
    bounces once and lies there until it fades."""

    def __init__(self, ground: Vec2, velocity: Vec2, rise: float, size: int, color, life=48):
        super().__init__(life)
        self.ground, self.velocity, self.size, self.color = ground, velocity, size, color
        self.height, self.rise = 4.0, rise

    def update(self) -> None:
        super().update()
        self.height += self.rise
        self.rise -= 0.35
        if self.height <= 0:
            self.height = 0.0
            self.rise = -self.rise * 0.35 if self.rise < -1.5 else 0.0
            self.velocity = self.velocity * 0.5
        self.ground = self.ground + self.velocity
        self.velocity = self.velocity * 0.97

    def draw(self, surface: pygame.Surface) -> None:
        if self.fade < 0.15 and self.age % 2:
            return  # blinks out
        x, y = _ints(self.ground)
        size = self.size
        if self.height > 1:
            blit_shadow(surface, (x, y), size + 2, max(2, size // 2))
        top = y - round(self.height) - size
        spin = (self.age // 3) % 2
        w, h = (size, size - 1) if spin else (size - 1, size)
        pygame.draw.rect(surface, OUTLINE, (x - w // 2 - 1, top - 1, w + 2, h + 2))
        pygame.draw.rect(surface, self.color, (x - w // 2, top, w, h))
        surface.fill(shade(self.color, 50), (x - w // 2, top, w, 1))


class Ember(Effect):
    """A spark thrown out of the fire, falling back and going out."""

    def __init__(self, pos: Vec2, velocity: Vec2, life: int = 26) -> None:
        super().__init__(life)
        self.pos, self.velocity = pos, velocity

    def update(self) -> None:
        super().update()
        self.pos = self.pos + self.velocity
        self.velocity = Vec2(self.velocity.x * 0.96, self.velocity.y + 0.12)

    def draw(self, surface: pygame.Surface) -> None:
        tone = FIRE_CORE if self.age < self.life // 3 else FIRE_HOT
        color = tuple(round(c * self.fade) for c in tone)
        blit_glow(surface, radial_glow(2, color, falloff=1.0), self.pos)


class MuzzleFlash(Effect):
    """The flash at the muzzle as a gun fires: a star stretched along the barrel, white
    at the heart, gone in a few frames."""

    def __init__(self, pos: Vec2, direction: Vec2, life: int = 4) -> None:
        super().__init__(life)
        self.pos = pos
        self.d = direction.normalized() if direction.length_sq() else Vec2(1, 0)

    def draw(self, surface: pygame.Surface) -> None:
        d, side = self.d, Vec2(-self.d.y, self.d.x)
        reach = 9 if self.age == 0 else 6
        blit_glow(surface, radial_glow(8 if self.age < 2 else 5, (120, 90, 30)), self.pos)
        tip = self.pos + d * reach
        for a, b, color, width in (
            (self.pos - d, tip, (255, 214, 120), 3),
            (self.pos + side * 3, self.pos - side * 3, (255, 214, 120), 1),
            (self.pos, tip - d * 2, (255, 255, 235), 1),
        ):
            pygame.draw.line(surface, color, _ints(a), _ints(b), width)
        if self.age == 0:
            surface.set_at(_ints(self.pos), (255, 255, 255))


class Tracer(Effect):
    """The streak a bullet leaves in the air for a frame or two."""

    def __init__(self, start: Vec2, end: Vec2, life: int = 3) -> None:
        super().__init__(life)
        self.start, self.end = start, end

    def draw(self, surface: pygame.Surface) -> None:
        color = (255, 236, 170) if self.age == 0 else (200, 150, 70)
        pygame.draw.line(surface, color, _ints(self.start), _ints(self.end), 1)


class EffectsLayer:
    def __init__(self) -> None:
        self.effects: list[Effect] = []
        self._seed = 0

    def add(self, effect: Effect) -> None:
        self.effects.append(effect)

    def dust(
        self, pos: Vec2, count: int, spread: float = 1.2, size: float = 3, color=None, life=18
    ) -> None:
        for i in range(count):
            angle = 6.283 * i / count + self._seed * 0.7
            self._seed += 1
            direction = Vec2.from_angle(angle, spread)
            velocity = Vec2(direction.x, direction.y * 0.45)
            self.add(Dust(pos + velocity * 2, velocity, size, life, color or (176, 166, 150)))

    def explosion(
        self,
        center: Vec2,
        size: float,
        ground: Vec2 | None = None,
        debris=((120, 110, 104), (84, 76, 72)),
        pieces: int = 10,
    ) -> None:
        """A whole explosion of `size` px at `center`: flash, fireball, shockwaves, smoke
        rolling out and up, chunks of `debris` colors thrown around `ground` (the floor
        under the blast), and embers raining back."""
        self._seed += 1
        rng = random.Random(self._seed * 7919)
        ground = ground if ground is not None else center
        self.add(Flash(center, round(size * 1.4), FIRE_CORE, 10))
        self.add(Fireball(center, size, self._seed, life=round(16 + size * 0.25)))
        self.add(Ring(center, FIRE_HOT, size / 7, 18, 3))
        self.add(Ring(ground, (150, 130, 110), size / 11, 26, 2))
        for i in range(max(4, round(size / 5))):
            angle = 6.283 * i / max(4, round(size / 5)) + rng.uniform(-0.3, 0.3)
            push = Vec2.from_angle(angle, rng.uniform(0.6, 1.4) * size / 24)
            start = center + push * (size / 14)
            velocity = Vec2(push.x, push.y * 0.5 - rng.uniform(0.2, 0.7))
            self.add(Smoke(start, velocity, rng.uniform(0.18, 0.3) * size, rng.randint(36, 60)))
        for _ in range(pieces):
            angle = rng.uniform(0, 6.283)
            velocity = Vec2.from_angle(angle, rng.uniform(0.8, 2.2) * size / 28)
            velocity = Vec2(velocity.x, velocity.y * 0.5)
            color = rng.choice(debris)
            rise = rng.uniform(2.0, 4.5)
            self.add(Debris(ground, velocity, rise, rng.randint(2, 4), color, rng.randint(40, 70)))
        for _ in range(round(size / 2.5)):
            angle = rng.uniform(3.4, 6.0)  # mostly upward
            velocity = Vec2.from_angle(angle, rng.uniform(1.2, 3.2) * min(2.0, size / 30))
            self.add(Ember(center, velocity, rng.randint(18, 34)))

    def muzzle_flash(self, pos: Vec2, velocity: Vec2) -> None:
        """A gun going off at `pos`, firing along `velocity`: the flash, and a wisp of
        smoke left hanging in front of the barrel."""
        self._seed += 1
        direction = velocity.normalized() if velocity.length_sq() else Vec2(1, 0)
        self.add(MuzzleFlash(pos, direction))
        drift = direction * 0.35 + Vec2(0, -0.25)
        self.add(Smoke(pos + direction * 4, drift, 3.5, 22))

    def tracer(self, start: Vec2, end: Vec2) -> None:
        self.add(Tracer(start, end))

    def smoke_column(self, base: Vec2, size: float) -> None:
        """One more puff for smoke still rising off something burning."""
        self._seed += 1
        rng = random.Random(self._seed * 104729)
        drift = Vec2(rng.uniform(-0.3, 0.3), -rng.uniform(0.5, 1.0))
        spot = base + Vec2(rng.uniform(-size, size) * 0.4, 0)
        self.add(Smoke(spot, drift, rng.uniform(0.25, 0.4) * size, rng.randint(40, 60)))

    def focus(self, center: Vec2, heavy: bool) -> None:
        self._seed += 1
        inner, outer, count = (10, 30, 14) if heavy else (7, 18, 9)
        self.add(FocusLines(center, inner, outer, count, self._seed))

    def update(self) -> None:
        for effect in self.effects:
            effect.update()
        self.effects = [e for e in self.effects if not e.done]

    def draw(self, surface: pygame.Surface) -> None:
        for effect in self.effects:
            effect.draw(surface)


def _swirl(surface: pygame.Surface, center: Vec2, radius: float, turn: float, color, pale) -> None:
    """One vortex seen from above: three arms of air winding into an eye, flattened a
    little because the camera is not straight overhead."""
    for arm in range(3):
        points = []
        for step in range(7):
            far = 0.25 + 0.75 * step / 6
            angle = turn + arm * math.tau / 3 + far * 2.6
            points.append(
                _ints(
                    center
                    + Vec2(math.cos(angle) * radius * far, math.sin(angle) * radius * far * 0.55)
                )
            )
        pygame.draw.lines(surface, OUTLINE, False, points, 3)
        pygame.draw.lines(surface, pale, False, points, 1)
    box = pygame.Rect(0, 0, round(radius * 2), max(2, round(radius * 1.1)))
    box.center = _ints(center)
    pygame.draw.ellipse(surface, color, box, 1)
    pygame.draw.circle(surface, OUTLINE, _ints(center), 2)
    pygame.draw.circle(surface, (255, 255, 255), _ints(center), 1)


def draw_shock(surface: pygame.Surface, center: Vec2, radius: float, tick: int, color) -> None:
    """A blow that lands on the floor: rings running out across the ground, cracks under
    them, and the dust they throw up."""
    pale = tuple(min(255, c + 60) for c in color)
    for ring in range(3):
        grow = radius * (0.45 + 0.28 * ring)
        box = pygame.Rect(0, 0, round(grow * 2), max(3, round(grow * 0.85)))
        box.center = _ints(center)
        pygame.draw.ellipse(surface, OUTLINE, box.inflate(2, 2), 3)
        pygame.draw.ellipse(surface, pale if ring == 0 else color, box, 1)
    for i in range(7):
        angle = math.tau * i / 7 + (tick % 7) * 0.1
        start = center + Vec2(math.cos(angle) * radius * 0.3, math.sin(angle) * radius * 0.26)
        end = center + Vec2(math.cos(angle) * radius * 0.95, math.sin(angle) * radius * 0.8)
        pygame.draw.line(surface, OUTLINE, _ints(start), _ints(end), 3)
        pygame.draw.line(surface, pale, _ints(start), _ints(end), 1)
    blit_glow(
        surface, radial_glow(round(radius * 0.7), tuple(c // 2 for c in color)), _ints(center)
    )


def draw_vortices(
    surface: pygame.Surface,
    origin: Vec2,
    aim: Vec2,
    tick: int,
    length: float,
    color,
    grow: float = 1.0,
    width: float = 12.0,
) -> None:
    """Two tornadoes, one spun up by each forearm. `grow` is how far the move has wound
    up: at 0 the forearms are whirling at his sides and there is barely a draught, at 1
    both storms are out at full length, swallowing everything between them."""
    d = aim.normalized() if aim.length_sq() else Vec2(1, 0)
    side = _side(d)
    reach = max(8.0, length * grow)
    mouth = 3.0 + (width - 3.0) * grow
    pale = tuple(min(255, c + 80) for c in color)
    deep = tuple(c // 2 for c in color)
    count = max(2, min(6, round(reach / 26)))
    for which, offset in enumerate((-7.0, 7.0)):
        base = origin + side * offset
        spin = tick * 0.32 + which * math.pi
        trail = [_ints(base)]
        for i in range(count):
            t = (i + 1) / count
            center = base + d * (reach * t) - Vec2(0, 4 + t * 10)
            radius = (3.0 + (mouth - 3.0) * t) * (0.85 + 0.15 * math.sin(tick * 0.3 + i))
            trail.append(_ints(center))
            _swirl(surface, center, radius, spin + i * 0.9, color, pale)
            if grow >= 1.0:  # grit torn off the floor, riding round the outside
                angle = spin * 1.9 + i * 1.7
                grit = center + Vec2(math.cos(angle) * radius * 1.2, math.sin(angle) * radius * 0.7)
                pygame.draw.circle(surface, (255, 255, 255), _ints(grit), 1)
        pygame.draw.lines(surface, deep, False, trail, 1)  # the draught between them
    glow = radial_glow(round(10 + reach * 0.22), (50, 70, 80))
    blit_glow(surface, glow, _ints(origin + d * (reach * 0.5)))


def _fill_shape(surface: pygame.Surface, points, color, alpha: int) -> None:
    """A see-through polygon: the body of something you can still see the floor through."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    left, top = min(xs) - 1, min(ys) - 1
    size = (max(2, max(xs) - left + 2), max(2, max(ys) - top + 2))
    layer = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.polygon(layer, (*color, alpha), [(x - left, y - top) for x, y in points])
    surface.blit(layer, (left, top))


def draw_blade_fan(
    surface: pygame.Surface, start: Vec2, aim: Vec2, length: float, spread: float, tick: int, color
) -> None:
    """A sheet of light blades thrown out at once, fanned across everything in front."""
    d = aim.normalized() if aim.length_sq() else Vec2(1, 0)
    side = _side(d)
    pale = tuple(min(255, c + 70) for c in color)
    for i in range(9):
        offset = (i - 4) / 4 * spread
        out = 0.55 + 0.45 * ((i * 3 + tick) % 7) / 6
        base = start + side * (offset * 0.35) + Vec2(0, offset * 0.12)
        tip = base + d * (length * out) + side * (offset * 0.5)
        pygame.draw.line(surface, OUTLINE, _ints(base), _ints(tip), 4)
        pygame.draw.line(surface, color, _ints(base), _ints(tip), 2)
        pygame.draw.line(surface, (255, 255, 255), _ints(base + (tip - base) * 0.6), _ints(tip), 1)
        pygame.draw.circle(surface, pale, _ints(tip), 2)
    blit_glow(
        surface,
        radial_glow(round(16 + length * 0.12), tuple(c // 2 for c in color)),
        _ints(start + d * (length * 0.4)),
    )


def draw_wind_beam(
    surface: pygame.Surface, start: Vec2, aim: Vec2, length: float, tick: int, color
) -> None:
    """The air stream out of a horn: a straight razor of compressed air with turbulence
    boiling off both sides of it, and the split it leaves in the air at the far end."""
    d = aim.normalized() if aim.length_sq() else Vec2(1, 0)
    side = _side(d)
    tip = start + d * length
    # The horn itself, out of his forehead: a drill, and the stream leaves its point.
    horn = [
        _ints(start - d * 3 + side * 4),
        _ints(start + d * 9),
        _ints(start - d * 3 - side * 4),
    ]
    pygame.draw.polygon(surface, OUTLINE, horn)
    pygame.draw.polygon(surface, (214, 198, 150), horn, 1)
    for ring in range(3):
        along = start + d * (ring * 3)
        pygame.draw.line(
            surface,
            (120, 104, 70),
            _ints(along + side * (3.4 - ring)),
            _ints(along - side * (3.4 - ring)),
            1,
        )
    start = start + d * 9
    tip = start + d * length
    pygame.draw.line(surface, OUTLINE, _ints(start), _ints(tip), 7)
    pygame.draw.line(surface, color, _ints(start), _ints(tip), 5)
    pygame.draw.line(surface, (220, 245, 255), _ints(start), _ints(tip), 3)
    pygame.draw.line(surface, (255, 255, 255), _ints(start), _ints(tip), 1)
    steps = max(4, round(length / 14))
    for step in range(steps):
        t = (step + (tick % 6) / 6) / steps
        swell = 4 + 7 * math.sin(t * 3.0)
        axis = start + d * (length * t)
        for way in (1, -1):
            curl = [
                _ints(axis + side * (swell * way) - d * 6),
                _ints(axis + side * (swell * 1.5 * way)),
                _ints(axis + side * (swell * way) + d * 7),
            ]
            pygame.draw.lines(surface, color, False, curl, 1)
    # Where it lands, the air itself is split in two.
    for way in (1, -1):
        crack = [
            _ints(tip),
            _ints(tip + d * 7 + side * (9 * way)),
            _ints(tip + d * 2 + side * (18 * way)),
        ]
        pygame.draw.lines(surface, (255, 255, 255), False, crack, 1)
    blit_glow(surface, radial_glow(14, (90, 120, 130)), _ints(start))
    blit_glow(surface, radial_glow(18, (120, 150, 160)), _ints(tip))


def draw_cables(
    surface: pygame.Surface, start: Vec2, aim: Vec2, length: float, spread: float, tick: int
) -> None:
    """Steel cables thrown out in a fan, taut, each ending in a hooked weight: the trap
    is already laid across everything in front of him."""
    d = aim.normalized() if aim.length_sq() else Vec2(1, 0)
    side = _side(d)
    for i in range(5):
        offset = (i - 2) / 2 * spread
        out = min(1.0, (tick % 7) / 7 + 0.55)  # they snap taut, then thrum
        end = start + d * (length * out) + side * offset
        sag = side * (offset * 0.15) + Vec2(0, 2 + abs(offset) * 0.1)
        mid = (start + end) * 0.5 + sag
        curve = [_ints(start), _ints(mid), _ints(end)]
        pygame.draw.lines(surface, OUTLINE, False, curve, 3)
        pygame.draw.lines(surface, (214, 206, 186), False, curve, 1)
        pygame.draw.circle(surface, OUTLINE, _ints(end), 3)
        pygame.draw.circle(surface, (150, 142, 126), _ints(end), 2)
        pygame.draw.line(surface, (240, 236, 220), _ints(end), _ints(end + d * 4), 1)
    blit_glow(surface, radial_glow(12, (80, 76, 60)), _ints(start + d * 6))


def draw_blood_jet(
    surface: pygame.Surface, start: Vec2, aim: Vec2, length: float, tick: int
) -> None:
    """Boiling blood pumped out of a vein: a thick dark jet, orange where it is hottest,
    spitting drops and steam the whole way along."""
    d = aim.normalized() if aim.length_sq() else Vec2(1, 0)
    side = _side(d)
    points, steps = [], max(4, round(length / 10))
    for step in range(steps + 1):
        t = step / steps
        wobble = math.sin(tick * 0.4 + t * 5.0) * (2 + 4 * t)
        points.append(_ints(start + d * (length * t) + side * wobble))
    pygame.draw.lines(surface, OUTLINE, False, points, 7)
    pygame.draw.lines(surface, (120, 16, 24), False, points, 5)
    pygame.draw.lines(surface, (198, 42, 30), False, points, 3)
    pygame.draw.lines(surface, (255, 166, 60), False, points, 1)
    for i, point in enumerate(points):
        if (i + tick // 2) % 3:
            continue
        drop = Vec2(*point) + side * ((i % 2 * 2 - 1) * (4 + i)) - Vec2(0, 3 + i)
        pygame.draw.circle(surface, (198, 42, 30), _ints(drop), 2)
        surface.set_at(_ints(drop - Vec2(0, 2)), (255, 196, 120))
    blit_glow(surface, radial_glow(13, (120, 50, 20)), points[0])
    blit_glow(surface, radial_glow(10, (140, 60, 20)), points[-1])


def draw_flame_jet(
    surface: pygame.Surface, start: Vec2, aim: Vec2, length: float, tick: int
) -> None:
    """A flamethrower's jet: a cone of fire widening away from the nozzle, white-hot at
    its root and orange at its ragged edge, licking and flickering the whole way."""
    d = aim.normalized() if aim.length_sq() else Vec2(1, 0)
    side = _side(d)
    rng = random.Random(tick * 17 + round(start.x))
    steps = max(5, round(length / 6))
    for step in range(steps, -1, -1):  # the far, wide end first: the hot core on top
        t = step / steps
        spot = start + d * (length * t) + side * (math.sin(tick * 0.5 + t * 7) * 3 * t)
        radius = 2 + 9 * t + rng.uniform(-1.5, 1.5) * t
        outer, mid, core = FLAME
        pygame.draw.circle(surface, OUTLINE, _ints(spot), round(radius) + 1)
        pygame.draw.circle(surface, outer, _ints(spot), round(radius))
        pygame.draw.circle(surface, mid, _ints(spot - d * 1.5), max(1, round(radius * 0.65)))
        if t < 0.6:
            pygame.draw.circle(surface, core, _ints(spot - d * 2), max(1, round(radius * 0.35)))
    for _ in range(5):  # tongues of fire breaking off the edge
        t = rng.uniform(0.4, 1.0)
        spot = start + d * (length * t) + side * rng.uniform(-9, 9) * t - Vec2(0, rng.uniform(2, 7))
        surface.set_at(_ints(spot), (255, 224, 112))
    blit_glow(surface, radial_glow(16, (140, 60, 10)), start + d * (length * 0.5))


def draw_gun(surface: pygame.Surface, start: Vec2, aim: Vec2, tick: int) -> None:
    """A submachine gun held out at the hip: body, drum, barrel, and the muzzle lit."""
    d = aim.normalized() if aim.length_sq() else Vec2(1, 0)
    side = _side(d)
    body_a, body_b = start + d * 2, start + d * 11
    pygame.draw.line(surface, OUTLINE, _ints(body_a - side), _ints(body_b - side), 5)
    pygame.draw.line(surface, (70, 66, 78), _ints(body_a), _ints(body_b), 3)
    pygame.draw.line(surface, (120, 112, 126), _ints(body_a), _ints(body_b), 1)
    drum = start + d * 6 + side * 3
    pygame.draw.circle(surface, OUTLINE, _ints(drum), 4)
    pygame.draw.circle(surface, (96, 88, 104), _ints(drum), 3)
    muzzle = start + d * 18
    pygame.draw.line(surface, OUTLINE, _ints(body_b), _ints(muzzle), 4)
    pygame.draw.line(surface, (150, 142, 158), _ints(body_b), _ints(muzzle), 2)
    pygame.draw.line(surface, (90, 62, 40), _ints(start - d * 2), _ints(start + d * 3), 3)  # stock
    if tick % 4 < 2:  # the muzzle flash, every other pair of frames
        blit_glow(surface, radial_glow(10, (150, 110, 30)), _ints(muzzle))
        pygame.draw.circle(surface, (255, 236, 170), _ints(muzzle + d * 2), 2)


def draw_smear(
    surface: pygame.Surface,
    origin: Vec2,
    aim: Vec2,
    reach: float,
    color,
    t: float,
    heavy: bool = False,
) -> None:
    """The smear of one blow, as animators draw it: a crescent swept by the fist or the
    foot from behind the shoulder to the end of its reach. `t` goes from 0 (the blow
    lands) to 1 (it is spent): the crescent thins and fades."""
    if reach <= 2 or t >= 1:
        return
    d = aim.normalized() if aim.length_sq() else Vec2(1, 0)
    sweep = math.radians(80 if heavy else 45)
    outer = reach * (1.05 if heavy else 1.0)
    inner = outer * (0.62 + 0.3 * t)
    start, end = d.angle() - sweep, d.angle() + sweep * 0.18
    steps = 9
    arc_out = [origin + _flat(start + (end - start) * i / steps, outer) for i in range(steps + 1)]
    arc_in = [origin + _flat(start + (end - start) * i / steps, inner) for i in range(steps + 1)]
    pad = outer + 4
    layer = pygame.Surface((round(pad * 2), round(pad * 2)), pygame.SRCALPHA)
    corner = origin - Vec2(pad, pad)

    def local(p: Vec2) -> tuple[int, int]:
        return _ints(p - corner)

    fade = 1 - t
    body = tuple(min(255, c + 90) for c in color)
    pygame.draw.polygon(
        layer, (*body, round(95 * fade)), [local(p) for p in arc_out + arc_in[::-1]]
    )
    # The leading edge, bright where the fist is now (the end of the sweep).
    for i in range(steps // 2, steps):
        alpha = round(255 * fade * (i - steps // 2 + 1) / (steps - steps // 2))
        pygame.draw.line(layer, (255, 255, 245, alpha), local(arc_out[i]), local(arc_out[i + 1]), 2)
    surface.blit(layer, _ints(corner))


def _flat(angle: float, radius: float) -> Vec2:
    """A point on a circle seen from the game's slanted camera: a little flattened."""
    return Vec2(math.cos(angle) * radius, math.sin(angle) * radius * 0.8)


def draw_flurry(
    surface: pygame.Surface,
    origin: Vec2,
    aim: Vec2,
    color,
    seed: int,
    length: float,
    count: int = 11,
    kind: str = "fists",
    size: int = 1,
) -> None:
    """A barrage: many ghostly arms and fists (or rapier thrusts) at once, a new random
    spread every frame, so it reads as hundreds of blows. `size` thickens everything
    (close-ups)."""
    rng = random.Random(seed)
    d = aim.normalized() if aim.length_sq() else Vec2(1, 0)
    side = _side(d)
    margin = 8 * size
    left = min(origin.x, origin.x + d.x * length) - length
    top = min(origin.y, origin.y + d.y * length) - length
    extent = round(length * 2 + 2 * margin)
    layer = pygame.Surface((extent, extent), pygame.SRCALPHA)
    offset = Vec2(left - margin, top - margin)

    def local(p: Vec2) -> tuple[int, int]:
        return _ints(p - offset)

    fists: list[tuple[float, float, Vec2]] = []  # (depth, distance, tip), drawn back to front
    for _ in range(count):
        dist = rng.uniform(length * 0.35, length)
        lateral = rng.uniform(-1, 1) * dist * 0.5
        lift = rng.uniform(-7, 4) * size
        tip = origin + d * dist + side * lateral + Vec2(0, lift)
        if kind == "clackers":
            _barrage_clacker(layer, local, rng, origin, tip, color, size)
            continue
        if kind == "stomps":
            _barrage_stomp(layer, local, rng, origin, tip, d, color, size)
            continue
        if kind == "blade":
            pygame.draw.line(layer, (*OUTLINE, 200), local(origin), local(tip), 2 * size + 1)
            pygame.draw.line(layer, (*STEEL, 230), local(origin), local(tip), size)
            pygame.draw.circle(layer, (255, 255, 255, 255), local(tip), size)
            continue
        fists.append((rng.random(), dist, tip))
    for depth, dist, tip in sorted(fists, key=lambda f: f[0]):
        _barrage_fist(layer, local, rng, origin, tip, d, side, color, depth, size)
        if dist > length * 0.82 and depth > 0.45 and rng.random() < 0.55:
            # It lands: a little star where the knuckles meet the body.
            for k in range(4):
                ray = Vec2.from_angle(rng.uniform(0, math.tau) + k * math.pi / 2, 4 * size)
                pygame.draw.line(layer, (255, 255, 240, 230), local(tip), local(tip + ray), 1)
    surface.blit(layer, _ints(offset))


def _barrage_clacker(layer, local, rng, origin, tip, color, size) -> None:
    """One swing of Joseph's clackers: a cord bowed by the spin out of his hand, and the
    steel ball at its end, lit gold by the Ripple it carries (`color`)."""
    hand = origin + Vec2(rng.uniform(-3, 3), rng.uniform(-2, 2)) * size
    bow = Vec2(-(tip - hand).y, (tip - hand).x) * rng.uniform(-0.35, 0.35)
    mid = (hand + tip) * 0.5 + bow
    pygame.draw.lines(layer, (*OUTLINE, 220), False, [local(hand), local(mid), local(tip)], size)
    r = 3 * size
    pygame.draw.circle(layer, (*shade(color, -40), 120), local(tip), r + 2 * size)  # the glow
    pygame.draw.circle(layer, (*OUTLINE, 255), local(tip), r + size)
    pygame.draw.circle(layer, (*STEEL_DARK, 255), local(tip), r)
    x, y = local(tip)
    layer.fill((*STEEL, 255), (x - size, y - size, size, size))
    layer.fill((*shade(color, 60), 255), (x + size // 2, y, size, size))


def _barrage_stomp(layer, local, rng, origin, tip, d, color, size) -> None:
    """One stamp of a barrage of kicks: a leg driven down from the hip, the sole of the
    foot landing flat where the blow hits, with a streak of the stamp above it."""
    hip = origin + Vec2(rng.uniform(-3, 3), 4) * size
    sole = tip + Vec2(0, rng.uniform(2, 8)) * size
    axis = sole - hip
    if axis.length_sq() < 1:
        return
    u = axis.normalized()
    perp = Vec2(-u.y, u.x)
    thigh, shin = 2.6 * size, 1.8 * size
    leg = [hip + perp * thigh, sole + perp * shin, sole - perp * shin, hip - perp * thigh]
    pygame.draw.polygon(layer, (*shade(color, -45), 170), [local(p) for p in leg])
    toe = sole + d * 4 * size
    heel = sole - d * 2 * size
    pygame.draw.line(layer, (*OUTLINE, 255), local(heel), local(toe), 4 * size)
    pygame.draw.line(layer, (*shade(color, 30), 255), local(heel), local(toe), 2 * size)
    for k in (-1, 1):
        a = sole + perp * (k * 2 * size) - u * 4 * size
        pygame.draw.line(layer, (255, 255, 255, 110), local(a), local(a - u * 9 * size), 1)


def _barrage_fist(layer, local, rng, origin, tip, d, side, color, depth, size) -> None:
    """One arm of a barrage: a blurred arm tapering from the shoulder, streaks of speed
    behind a solid fist with its knuckles catching the light. `depth` 0 is far (dark,
    faint, small), 1 is near (bright, solid, big)."""
    shoulder = origin + side * rng.uniform(-4, 4) * size + Vec2(0, rng.uniform(-2, 2))
    axis = tip - shoulder
    if axis.length_sq() < 1:
        return
    u = axis.normalized()
    perp = Vec2(-u.y, u.x)
    radius = (2.4 + 1.3 * depth) * size
    wrist = tip - u * radius
    near, far = 0.5 * size, (1.3 + 0.9 * depth) * size
    arm = [shoulder + perp * near, wrist + perp * far, wrist - perp * far, shoulder - perp * near]
    arm_color = shade(color, round(-55 + 45 * depth))
    pygame.draw.polygon(layer, (*arm_color, round(60 + 130 * depth)), [local(p) for p in arm])
    for k in (-1, 0, 1):
        a = tip + perp * (k * far) - d * radius
        b = a - d * rng.uniform(7, 15) * size
        pygame.draw.line(layer, (255, 255, 255, round(40 + 90 * depth)), local(a), local(b), 1)
    r = max(1, round(radius))
    pygame.draw.circle(layer, (*OUTLINE, round(150 + 105 * depth)), local(tip), r + size)
    pygame.draw.circle(layer, (*shade(color, round(-25 + 65 * depth)), 255), local(tip), r)
    knuckles = tip + d * (r * 0.45)
    for k in (-1, 1):
        x, y = local(knuckles + perp * (k * r * 0.45))
        layer.fill((*shade(color, 110), 255), (x, y, size, size))


def draw_rush_backdrop(surface: pygame.Surface, center: Vec2, color, tick: int) -> None:
    """Manga speed lines rushing in on the point a barrage pounds: the arena around it
    darkens a little and streaks converge on it, a new spread every frame."""
    width, height = surface.get_size()
    layer = pygame.Surface((width, height), pygame.SRCALPHA)
    layer.fill((8, 4, 18, 70))
    rng = random.Random(tick * 31)
    pale = shade(color, 80)
    for _ in range(30):
        angle = rng.uniform(0, math.tau)
        inner = rng.uniform(34, 70)
        outer = inner + rng.uniform(90, 260)
        a = center + Vec2.from_angle(angle, inner)
        b = center + Vec2.from_angle(angle, outer)
        tone = (255, 255, 255, rng.randint(40, 95)) if rng.random() < 0.6 else (*pale, 70)
        pygame.draw.line(layer, tone, _ints(a), _ints(b), rng.choice((1, 1, 2)))
    surface.blit(layer, (0, 0))


def draw_thread(surface: pygame.Surface, a: Vec2, b: Vec2, color, tick: int) -> None:
    """A fine thread of a Stand stretched between two points: a bright strand in its
    color over a faint halo, two glints running along it at their own pace, and now and
    then a pixel catching the light."""
    d = b - a
    length = d.length()
    if length < 1:
        return
    side = Vec2(-d.y, d.x) * (1 / length)
    halo = shade(color, -55)
    pygame.draw.line(surface, halo, _ints(a + side), _ints(b + side), 1)
    core = shade(color, 35) if (tick // 8) % 2 else shade(color, 15)
    pygame.draw.line(surface, core, _ints(a), _ints(b), 1)
    seed = (a.x * 0.013 + b.y * 0.007) % 1.0
    for speed, offset in ((0.03, 0.0), (0.019, 0.5)):
        t = (tick * speed + seed + offset) % 1.0
        spot = a + d * t
        blit_glow(surface, radial_glow(4, shade(color, -10)), spot)
        surface.set_at(_ints(spot), (255, 255, 240))
    if (tick + int(seed * 97)) % 23 == 0:
        surface.set_at(_ints(a + d * ((seed * 7.3) % 1.0)), (255, 255, 255))


# Status effects: what a body looks like while something keeps working on it ------------

FLAME = ((216, 84, 28), (240, 144, 28), (255, 224, 112))
FROST = ((90, 154, 216), (154, 216, 255), (255, 255, 255))
CURRENT = ((240, 208, 32), (255, 251, 200))


def draw_burning(surface: pygame.Surface, center: Vec2, height: float, tick: int) -> None:
    """Flames standing up off a body: three tongues, each on its own rhythm, leaning the
    way a flame leans as it rises."""
    dark, mid, pale = FLAME
    # Along the body and at the feet, never over the face: the fighter has to stay
    # readable while he burns.
    for i, (side, level) in enumerate(((-1, 0.12), (1, 0.38), (-1, 0.62))):
        phase = tick * 0.34 + i * 2.1
        x = center.x + side * 5 + math.sin(phase) * 1.6
        base = center.y - height * level
        tall = 5 + round(2.5 * (1 + math.sin(phase * 1.7)))
        lean = math.sin(phase * 0.8) * 1.8
        tip = Vec2(x + lean, base - tall)
        pygame.draw.line(surface, dark, (round(x), round(base)), _ints(tip), 3)
        pygame.draw.line(surface, mid, (round(x), round(base)), _ints(tip), 1)
        surface.fill(pale, (round(tip.x), round(tip.y), 1, 1))
    glow = radial_glow(round(height * 0.5), (72, 24, 4))
    blit_glow(surface, glow, center + Vec2(0, -height * 0.4))


def draw_frozen(surface: pygame.Surface, center: Vec2, height: float, tick: int) -> None:
    """Frost on a body: little crystals that catch the light one after another."""
    cold, ice, white = FROST
    for i in range(5):
        angle = math.tau * i / 5 + tick * 0.02
        spot = center + Vec2(math.cos(angle) * 7, -height * 0.5 + math.sin(angle) * 6)
        lit = (tick // 6 + i) % 5 == 0
        color = white if lit else (ice if i % 2 else cold)
        x, y = _ints(spot)
        surface.fill(color, (x - 1, y, 3, 1))
        surface.fill(color, (x, y - 1, 1, 3))
    blit_glow(
        surface, radial_glow(round(height * 0.45), (12, 36, 64)), center + Vec2(0, -height * 0.45)
    )


def draw_current(surface: pygame.Surface, center: Vec2, height: float, tick: int) -> None:
    """A current running over a body: short arcs that jump somewhere else every frame."""
    gold, white = CURRENT
    rng = random.Random(tick // 2)
    for _ in range(3):
        top = center + Vec2(rng.uniform(-6, 6), -height * rng.uniform(0.25, 0.85))
        point = top
        for step in range(3):
            point = point + Vec2(rng.uniform(-4, 4), rng.uniform(2, 5))
            color = white if step == 0 else gold
            pygame.draw.line(surface, color, _ints(top), _ints(point), 1)
            top = point
    if (tick // 3) % 2 == 0:
        blit_glow(
            surface, radial_glow(round(height * 0.4), (56, 48, 8)), center + Vec2(0, -height * 0.4)
        )


STATUS_DRAWINGS = {
    "burn": draw_burning,
    "chill": draw_frozen,
    "shock": draw_current,
    "magnet": draw_magnetized,
}


def draw_statuses(surface: pygame.Surface, center: Vec2, height: float, names, tick: int) -> None:
    """Whatever is burning, freezing or crackling on this body, drawn over it."""
    for name in names:
        drawing = STATUS_DRAWINGS.get(name)
        if drawing is not None:
            drawing(surface, center, height, tick)


# Arena hazards: things that fall, spikes that spring --------------------------------

BRASS, BRASS_DARK, BRASS_LIGHT = (196, 150, 64), (128, 92, 40), (250, 214, 120)
CANDLE = (255, 236, 190)
SNOW, SNOW_SHADE = (232, 238, 248), (176, 188, 212)
SPIKE, SPIKE_LIGHT = (164, 160, 168), (226, 224, 230)


def draw_drop_shadow(surface: pygame.Surface, spot: Vec2, radius: float, warning: float) -> None:
    """The floor going dark where something is about to land: it grows as it falls."""
    size = max(2, round(radius * (0.35 + 0.65 * warning)))
    alpha = round(60 + 110 * warning)
    shadow = pygame.Surface((size * 2, size), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, alpha), shadow.get_rect())
    surface.blit(shadow, (round(spot.x) - size, round(spot.y) - size // 2))
    if warning > 0.5:  # the last moment: a ring that says "move"
        pygame.draw.ellipse(
            surface,
            (255, 90, 70),
            (round(spot.x - radius), round(spot.y - radius / 2), round(radius * 2), round(radius)),
            1,
        )


def draw_chandelier(surface: pygame.Surface, center: Vec2, scale: float = 1.0) -> None:
    """A brass chandelier seen from above: a ring of arms, a candle on each."""
    ring = max(4, round(12 * scale))
    pygame.draw.circle(surface, OUTLINE, _ints(center), ring + 2)
    pygame.draw.circle(surface, BRASS_DARK, _ints(center), ring + 1, 2)
    pygame.draw.circle(surface, BRASS, _ints(center), ring, 1)
    for i in range(8):
        arm = center + Vec2.from_angle(math.tau * i / 8, ring)
        pygame.draw.line(surface, BRASS_DARK, _ints(center), _ints(arm), 1)
        surface.fill(CANDLE, (round(arm.x), round(arm.y) - 2, 1, 2))
    pygame.draw.circle(surface, BRASS_LIGHT, _ints(center), max(2, ring // 3))


def draw_chandelier_wreck(surface: pygame.Surface, spot: Vec2, seed: int) -> None:
    """What is left on the floor: a bent ring, arms snapped off, glass everywhere."""
    rng = random.Random(seed)
    pygame.draw.ellipse(surface, OUTLINE, (spot.x - 13, spot.y - 6, 26, 12), 2)
    pygame.draw.ellipse(surface, BRASS_DARK, (spot.x - 12, spot.y - 5, 24, 10), 1)
    for _ in range(14):
        piece = spot + Vec2(rng.uniform(-22, 22), rng.uniform(-9, 9))
        color = rng.choice((BRASS, BRASS_DARK, (210, 230, 240)))
        surface.fill(color, (round(piece.x), round(piece.y), rng.choice((1, 2)), 1))


def draw_snow_slab(surface: pygame.Surface, center: Vec2, scale: float = 1.0) -> None:
    w, h = max(4, round(22 * scale)), max(3, round(12 * scale))
    rect = pygame.Rect(0, 0, w, h)
    rect.center = _ints(center)
    pygame.draw.rect(surface, OUTLINE, rect.inflate(2, 2), border_radius=3)
    pygame.draw.rect(surface, SNOW, rect, border_radius=3)
    surface.fill(SNOW_SHADE, (rect.x + 1, rect.bottom - 3, rect.w - 2, 2))


def draw_snow_wreck(surface: pygame.Surface, spot: Vec2, seed: int) -> None:
    rng = random.Random(seed)
    for _ in range(9):
        piece = spot + Vec2(rng.uniform(-18, 18), rng.uniform(-7, 7))
        size = rng.randint(3, 6)
        pygame.draw.ellipse(surface, SNOW_SHADE, (piece.x, piece.y + 1, size, size // 2 + 1))
        pygame.draw.ellipse(surface, SNOW, (piece.x, piece.y, size, size // 2 + 1))


# Nukesaku (JoJo Wiki, "Nukesaku", anime colours): small and pale, long black hair swept
# back, an orange cap with black stripes, dark burgundy tights under a tan vest, a light
# purple scarf. He comes down arms and legs spread, then crouches where he landed.
NUKE_SKIN = (232, 226, 236)
NUKE_HAIR = (26, 22, 32)
NUKE_CAP = (232, 138, 48)
NUKE_TIGHTS = (96, 30, 48)
NUKE_VEST = (196, 164, 112)
NUKE_SCARF = (196, 168, 226)


def _draw_nukesaku_body(surface: pygame.Surface, center: Vec2, spread: float) -> None:
    x, y = round(center.x), round(center.y)
    reach = round(5 + 3 * spread)
    for dx in (-reach, reach):  # arms and legs, thrown out
        pygame.draw.line(surface, OUTLINE, (x, y - 2), (x + dx, y - 5), 3)
        pygame.draw.line(surface, NUKE_TIGHTS, (x, y - 2), (x + dx, y - 5), 1)
        pygame.draw.line(surface, OUTLINE, (x, y + 3), (x + dx, y + 7), 3)
        pygame.draw.line(surface, NUKE_TIGHTS, (x, y + 3), (x + dx, y + 7), 1)
    body = pygame.Rect(x - 3, y - 4, 7, 9)
    surface.fill(OUTLINE, body.inflate(2, 2))
    surface.fill(NUKE_TIGHTS, body)
    surface.fill(NUKE_VEST, (body.x, body.y, body.w, 4))
    surface.fill(NUKE_SCARF, (body.x, body.y, body.w, 1))
    pygame.draw.circle(surface, OUTLINE, (x, y - 8), 4)
    pygame.draw.circle(surface, NUKE_SKIN, (x, y - 8), 3)
    surface.fill(NUKE_HAIR, (x - 3, y - 10, 7, 2))  # swept back
    surface.fill(NUKE_HAIR, (x - 2, y - 6, 1, 3))
    surface.fill(NUKE_CAP, (x - 2, y - 12, 5, 2))
    surface.set_at((x, y - 12), NUKE_HAIR)  # a black stripe


def draw_nukesaku(surface: pygame.Surface, center: Vec2, scale: float = 1.0) -> None:
    """Nukesaku jumping down from the gallery, arms and legs spread."""
    _draw_nukesaku_body(surface, center, scale)


def draw_nukesaku_landed(surface: pygame.Surface, spot: Vec2, seed: int) -> None:
    """Crouched where he landed, a moment, before he scurries off again."""
    _draw_nukesaku_body(surface, spot + Vec2(0, -6), 0.0)


def draw_knife_volley(surface: pygame.Surface, center: Vec2, scale: float = 1.0) -> None:
    """A volley of knives thrown in stopped time: a ring of them, points down, hanging."""
    for i in range(8):
        angle = math.tau * i / 8
        spot = center + Vec2(math.cos(angle) * 12 * scale, math.sin(angle) * 6 * scale)
        _draw_knife(surface, spot, Vec2(0, 1))


def draw_knives_stuck(surface: pygame.Surface, spot: Vec2, seed: int) -> None:
    """The knives after they came down: stuck in the floor, handles up."""
    rng = random.Random(seed)
    for _ in range(7):
        x = spot.x + rng.uniform(-14, 14)
        y = spot.y + rng.uniform(-6, 6)
        pygame.draw.line(surface, OUTLINE, (round(x), round(y)), (round(x), round(y) - 5), 3)
        pygame.draw.line(surface, LEATHER, (round(x), round(y) - 2), (round(x), round(y) - 5), 1)
        surface.set_at((round(x), round(y) - 1), STEEL)


MASK, MASK_RED = (226, 222, 230), (190, 40, 60)
ROBE, ROBE_DARK = (70, 36, 96), (44, 22, 62)
GOLD_TRIM, GAUNTLET = (220, 184, 70), (190, 194, 206)


def draw_death13(
    surface: pygame.Surface, foot: Vec2, facing: Vec2, raised: float, swing: int, flash: bool
) -> None:
    """Death Thirteen: no body under the cloak, a carnival mask with a fixed smile and a
    clown's nose, a mitre-like hat, metal arms, and the great scythe. `raised` 0 to 1 while
    it lifts the scythe; `swing` the frames left of the sweep."""
    blit_shadow(surface, (foot.x, foot.y), 18, 6)
    float_y = foot.y - 6
    side = 1 if facing.x >= 0 else -1
    # The cloak, floating, frayed at the hem.
    cloak = [
        (foot.x - 9, float_y - 22),
        (foot.x + 9, float_y - 22),
        (foot.x + 11, float_y),
        (foot.x + 5, float_y - 3),
        (foot.x, float_y + 1),
        (foot.x - 5, float_y - 3),
        (foot.x - 11, float_y),
    ]
    pygame.draw.polygon(surface, OUTLINE, [(round(x), round(y)) for x, y in cloak])
    inner = [(x * 0.92 + foot.x * 0.08, y + 1) for x, y in cloak]
    pygame.draw.polygon(
        surface, ROBE_DARK if flash else ROBE, [(round(x), round(y)) for x, y in inner]
    )
    surface.fill(GOLD_TRIM, (round(foot.x) - 8, round(float_y) - 22, 16, 2))  # the collar rings
    # The mask and the mitre.
    head = Vec2(foot.x, float_y - 28)
    pygame.draw.circle(surface, OUTLINE, head.as_ints(), 7)
    pygame.draw.circle(surface, (255, 255, 255) if flash else MASK, head.as_ints(), 6)
    surface.fill(OUTLINE, (round(head.x) - 3, round(head.y) - 1, 2, 2))  # the empty eyes
    surface.fill(OUTLINE, (round(head.x) + 2, round(head.y) - 1, 2, 2))
    surface.set_at((round(head.x), round(head.y) + 1), MASK_RED)  # the clown's nose
    pygame.draw.arc(
        surface, MASK_RED, (round(head.x) - 3, round(head.y) + 1, 7, 4), math.pi, math.tau, 1
    )
    mitre = [(head.x - 6, head.y - 4), (head.x, head.y - 17), (head.x + 6, head.y - 4)]
    pygame.draw.polygon(surface, OUTLINE, [(round(x), round(y)) for x, y in mitre])
    pygame.draw.polygon(
        surface,
        ROBE,
        [
            (round(x), round(y))
            for x, y in ((head.x - 4, head.y - 5), (head.x, head.y - 15), (head.x + 4, head.y - 5))
        ],
    )
    surface.fill(GOLD_TRIM, (round(head.x) - 5, round(head.y) - 5, 11, 2))
    # The metal arm and the scythe: raised behind it, then swept round in front.
    hand = Vec2(foot.x + side * 9, float_y - 16 - raised * 10)
    pygame.draw.line(
        surface, OUTLINE, (round(foot.x + side * 5), round(float_y - 20)), hand.as_ints(), 4
    )
    pygame.draw.line(
        surface, GAUNTLET, (round(foot.x + side * 5), round(float_y - 20)), hand.as_ints(), 2
    )
    if swing:
        angle = math.atan2(facing.y, facing.x) + (swing / 10 - 0.5) * 2.2
        blade_end = hand + Vec2.from_angle(angle, 26)
        pygame.draw.arc(
            surface,
            STEEL,
            (round(hand.x) - 24, round(hand.y) - 24, 48, 48),
            -angle - 0.6,
            -angle + 0.6,
            2,
        )
    else:
        blade_end = hand + Vec2(side * 4, -22 - raised * 6)
    pygame.draw.line(surface, OUTLINE, hand.as_ints(), blade_end.as_ints(), 3)
    pygame.draw.line(surface, GOLD_TRIM, hand.as_ints(), blade_end.as_ints(), 1)
    tip = blade_end + Vec2(-side * 12, 4)
    pygame.draw.polygon(
        surface, OUTLINE, [blade_end.as_ints(), (blade_end + Vec2(0, 4)).as_ints(), tip.as_ints()]
    )
    pygame.draw.line(surface, STEEL, blade_end.as_ints(), tip.as_ints(), 2)


ROAMER_LOOKS = {"death13": draw_death13}


def draw_roamer(surface: pygame.Surface, roamer) -> None:
    """Whatever walks the arena on its own, and its life above it once it is hurt."""
    drawing = ROAMER_LOOKS.get(roamer.defn.look)
    if drawing is None:
        return
    raised = 0.0
    if roamer.windup > 0 and roamer.defn.windup_f > 0:
        raised = 1.0 - roamer.windup / roamer.defn.windup_f
    drawing(surface, roamer.pos, roamer.facing, raised, roamer.swing, roamer.flash % 2 == 1)
    if roamer.hp < roamer.defn.hp:
        bar = pygame.Rect(0, 0, 24, 3)
        bar.midbottom = (round(roamer.pos.x), round(roamer.pos.y) - 56)
        surface.fill(OUTLINE, bar.inflate(2, 2))
        filled = round(bar.w * max(0, roamer.hp) / roamer.defn.hp)
        surface.fill((200, 60, 90), (bar.x, bar.y, filled, bar.h))


DROP_LOOKS = {
    "chandelier": draw_chandelier,
    "snow_slab": draw_snow_slab,
    "nukesaku": draw_nukesaku,
    "knives": draw_knife_volley,
}
WRECK_LOOKS = {
    "chandelier": draw_chandelier_wreck,
    "snow_slab": draw_snow_wreck,
    "nukesaku": draw_nukesaku_landed,
    "knives": draw_knives_stuck,
}
DROP_FALL = 0.35  # the last share of the warning, the thing is visibly falling


def draw_falling(surface: pygame.Surface, look: str, spot: Vec2, warning: float) -> None:
    """The thing itself, dropping from the top of the screen onto its shadow."""
    drawing = DROP_LOOKS.get(look)
    if drawing is None or warning < 1 - DROP_FALL:
        return
    t = (warning - (1 - DROP_FALL)) / DROP_FALL
    height = (1 - t * t) * (spot.y + 20)
    drawing(surface, spot - Vec2(0, height), 0.8 + 0.2 * t)


def draw_wreck(surface: pygame.Surface, look: str, spot: Vec2, seed: int) -> None:
    drawing = WRECK_LOOKS.get(look)
    if drawing is not None:
        drawing(surface, spot, seed)


def draw_spikes(surface: pygame.Surface, rect: pygame.Rect, up: float) -> None:
    """Spikes standing up out of a pit: `up` 1 when they have just sprung."""
    if up <= 0:
        return
    tall = max(1, round(9 * min(1.0, up * 2)))
    for y in range(rect.top + 6, rect.bottom - 1, 8):
        for x in range(rect.left + 4 + (y // 8 % 2) * 4, rect.right - 3, 8):
            pygame.draw.polygon(
                surface, OUTLINE, [(x - 2, y + 1), (x + 1, y - tall - 1), (x + 4, y + 1)]
            )
            pygame.draw.polygon(surface, SPIKE, [(x - 1, y), (x + 1, y - tall), (x + 3, y)])
            surface.set_at((x + 1, y - tall), SPIKE_LIGHT)
