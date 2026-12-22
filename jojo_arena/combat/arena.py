"""Closed arena with walls and destructible obstacles."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field

from jojo_arena.combat.hazards import Hazards
from jojo_arena.combat.rules import HZ
from jojo_arena.engine.data import seconds_to_frames
from jojo_arena.engine.geometry import Rect, RoundedRect, Vec2, push_circle_out_of_rect


@dataclass(frozen=True)
class CollapseDef:
    """A tall prop that does not just break: beaten down, it shakes and crumbles a
    moment, then comes down across the floor and crushes whoever is under it."""

    delay_f: int  # it crumbles this long before it falls (its shadow warns)
    reach: float  # how far toward the middle of the arena the top of it lands
    radius: float  # how wide the crash
    damage: int
    hitstun_f: int
    knockback: float  # px/frame, away from where it lands

    @classmethod
    def from_data(cls, data: dict) -> CollapseDef:
        return cls(
            delay_f=seconds_to_frames(data["delay_s"]),
            reach=data["reach"],
            radius=data["radius"],
            damage=data["damage"],
            hitstun_f=data["hitstun_f"],
            knockback=data.get("knockback", 0) / HZ,
        )


@dataclass(frozen=True)
class FinishDef:
    """A Situation Finish: when the blow that wins the whole fight is an ultimate that
    sends the loser toward this spot of the arena, the fight ends with them thrown into
    it, and the view plays the scene named by `look` for `length_f` frames."""

    spot: Vec2
    cone_deg: float  # how wide the aim may be, around the line to the spot
    look: str
    length_f: int

    @classmethod
    def from_data(cls, data: dict) -> FinishDef:
        return cls(
            spot=Vec2(*data["spot"]),
            cone_deg=data.get("cone_deg", 90),
            look=data["look"],
            length_f=seconds_to_frames(data["length_s"]),
        )

    def aimed(self, pos: Vec2, push: Vec2) -> bool:
        """Does a blow sending a body at `pos` along `push` send it toward the spot?"""
        toward = self.spot - pos
        if toward.length_sq() < 1e-6:
            return True  # already there
        if push.length_sq() < 1e-6:
            return False
        cos = push.normalized().dot(toward.normalized())
        return cos >= math.cos(math.radians(self.cone_deg / 2))


@dataclass
class Obstacle:
    kind: str
    rect: Rect
    max_hp: int
    hp: int = -1
    broken: bool = False
    flash: int = 0  # frames of "just got hit" feedback left
    throwable: bool = False  # can be picked up and thrown
    throw_damage: int = 0
    respawn_f: int = 0  # once broken, back in its place after this long (0 = never)
    home: Rect | None = None  # where it stands at the start, and comes back to
    respawn_left: int = 0
    carried_by: int | None = None  # index of the fighter holding it over their head
    flying: bool = False  # thrown: a projectile carries it
    collapse: CollapseDef | None = None  # beaten down, it falls across the floor
    crumbling: int = 0  # steps before it falls, once beaten down
    fall_at: Vec2 | None = None  # where it comes down (marked when it starts to crumble)

    FLASH_FRAMES = 8

    def __post_init__(self) -> None:
        if self.hp < 0:
            self.hp = self.max_hp
        if self.home is None:
            self.home = self.rect

    def tick(self) -> None:
        if self.flash:
            self.flash -= 1
        if self.crumbling:
            self.flash = max(self.flash, 2)  # it shakes the whole time it crumbles
        if self.broken and self.respawn_f and self.respawn_left > 0:
            self.respawn_left -= 1

    @property
    def solid(self) -> bool:
        return not self.broken and self.carried_by is None and not self.flying

    @property
    def free(self) -> bool:
        """Lying in the arena, whole, ready to be picked up."""
        return self.throwable and self.solid

    def shatter(self, at: Rect | None = None) -> None:
        """Broken to pieces (thrown, or smashed), maybe somewhere else than its home."""
        self.rect = at or self.rect
        self.hp, self.broken, self.flying, self.carried_by = 0, True, False, None
        self.respawn_left = self.respawn_f

    @property
    def ready_to_respawn(self) -> bool:
        return self.broken and self.respawn_f > 0 and self.respawn_left <= 0

    def respawn(self) -> None:
        self.rect, self.hp, self.broken, self.flash = self.home, self.max_hp, False, 0

    @property
    def breakable(self) -> bool:
        return self.max_hp > 0

    def damage(self, amount: float) -> bool:
        """Apply damage; return True only on the hit that breaks it. One that
        collapses stays up, crumbling, until it falls (the match brings it down)."""
        if self.broken or self.crumbling or not self.breakable:
            return False
        self.flash = self.FLASH_FRAMES
        self.hp = max(0, self.hp - round(amount))
        if self.hp == 0:
            if self.collapse is not None:
                self.crumbling = max(1, self.collapse.delay_f)
            else:
                self.shatter()
            return True
        return False


@dataclass
class Cage:
    """A ring of chains closed around both fighters: nobody leaves it until it falls."""

    center: Vec2
    radius: float
    frames_left: int
    owner: int  # who closed it


@dataclass
class Arena:
    bounds: RoundedRect
    spawns: tuple[Vec2, Vec2]
    obstacles: list[Obstacle] = field(default_factory=list)
    # Sunlight: patches of the floor where the sun shines in, from this step of the round.
    sun_windows: list[Rect] = field(default_factory=list)
    sun_after_f: int = 0
    sun_spread_f: int = 0  # frames for the beams to reach the far wall (0 = at once)
    sun_widen: float = 0.3  # how much wider a beam gets on the way, as a share of it
    # Windows shaded by something in front of them (a curtain): window index -> index of
    # that obstacle. While it stands, no sun comes through; once it is broken, it does.
    sun_blinds: dict[int, int] = field(default_factory=dict)
    cage: Cage | None = None
    hazards: Hazards = field(default_factory=Hazards)  # falling things, traps, slippery floor
    name: str = ""  # which arena this is (the view draws it by this name)
    # Weather that comes and goes (a sandstorm): seen by the players, never simulated.
    # Each item answers `active(tick)` and `strength(tick)`; the view draws them.
    weather: tuple = ()
    finish: FinishDef | None = None  # its Situation Finish, if it has one
    # Builds another arena by name, when an exit takes the fight there (stage layer).
    elsewhere: Callable[[str], Arena] | None = None

    def sun_spread(self, tick: int) -> float:
        """How far the sun has climbed: 0 when dawn breaks, 1 once it fills the room."""
        if not self.sun_windows or tick < self.sun_after_f:
            return 0.0
        if self.sun_spread_f <= 0:
            return 1.0
        return min(1.0, (tick - self.sun_after_f) / self.sun_spread_f)

    def sun_patch(self, window: Rect, spread: float) -> Rect:
        """The floor one window lights. The beam starts just under the window and
        lengthens toward the far wall as the sun climbs, widening a little on the way:
        at dawn there is shadow to hide in, and after a while there is none."""
        reach = max(0.0, self.bounds.rect.bottom - window.bottom)
        widen = window.w * self.sun_widen * spread
        return Rect(window.x - widen / 2, window.y, window.w + widen, window.h + reach * spread)

    def lit_windows(self) -> list[Rect]:
        """The windows the sun comes through: those with nothing standing in front."""
        return [
            window
            for i, window in enumerate(self.sun_windows)
            if i not in self.sun_blinds or self.obstacles[self.sun_blinds[i]].broken
        ]

    def in_sun(self, pos: Vec2, spread: float = 1.0) -> bool:
        return any(self.sun_patch(w, spread).contains(pos) for w in self.lit_windows())

    def constrain(self, pos: Vec2, radius: float) -> tuple[Vec2, Vec2 | None, Obstacle | None]:
        """Keep a body inside the walls and out of solid obstacles.

        Returns (new position, normal of the surface hit or None, obstacle hit or None).
        """
        normal: Vec2 | None = None
        hit: Obstacle | None = None
        for _ in range(2):  # second pass settles bodies wedged between two surfaces
            for obstacle in self.obstacles:
                if not obstacle.solid:
                    continue
                pushed = push_circle_out_of_rect(pos, radius, obstacle.rect)
                if pushed is not None:
                    pos, normal = pushed
                    hit = obstacle
            pos, wall_normal = self.bounds.constrain_circle(pos, radius)
            if wall_normal is not None:
                normal = wall_normal
            if self.cage is not None:
                away = pos - self.cage.center
                room = max(0.0, self.cage.radius - radius)
                if away.length_sq() > room * room:
                    out = away.normalized()
                    pos = self.cage.center + out * room
                    normal = out * -1
        return pos, normal, hit

    def obstacle_at(self, pos: Vec2, radius: float) -> Obstacle | None:
        for obstacle in self.obstacles:
            if obstacle.solid and push_circle_out_of_rect(pos, radius, obstacle.rect):
                return obstacle
        return None

    def outside_walls(self, pos: Vec2, radius: float) -> bool:
        constrained, _ = self.bounds.constrain_circle(pos, radius)
        return constrained.distance_to(pos) > 0.01
