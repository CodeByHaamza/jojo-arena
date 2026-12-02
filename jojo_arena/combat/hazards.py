"""Arena hazards: what the place itself does to whoever fights in it.

Three kinds, each described by a stage's data file and blind to who is fighting:

- a **drop**: something heavy falls from above, again and again, on a spot of the floor
  that is marked a moment before (a shadow growing on the floor);
- a **trap zone**: a patch of floor that springs when somebody is knocked into it;
- a **surface**: a floor that does not grip, where a body keeps sliding the way it was
  going (and gets carried further by a blow), or that drags at the feet (soft sand);
- an **exit**: a stretch of wall that gives way when somebody is slammed into it, and
  the fight goes on in another arena (named by the stage, built by the stage layer);
- a **roamer**: something that walks the arena on its own, raises its weapon and strikes
  whoever it reaches; the fighters can beat it back, and it comes back later;
- a **lurker**: something hidden in one spot (a pool of water) that belongs to one of the
  fighters: when the other makes a sound near it, it lashes out at where they were heard.

A kit style can be spared by a trap or a surface (`spare_style`): what that style
means is the stage's business, the engine only compares names.

Everything here is a pure function of the match state and the step counter: the spot
a drop falls on is chosen from the fighters' positions, never at random.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from jojo_arena.combat.rules import HZ
from jojo_arena.engine.data import seconds_to_frames
from jojo_arena.engine.geometry import Rect, Vec2


@dataclass(frozen=True)
class DropDef:
    """Something that falls on the floor, over and over (a chandelier, a rock)."""

    spots: tuple[Vec2, ...]  # where it can come down
    first_f: int  # it falls for the first time this far into the round...
    every_f: int  # ...then again this often
    warning_f: int  # its shadow is on the floor this long before it lands
    radius: float
    damage: int
    hitstun_f: int
    knockback: float  # px/frame, away from where it lands
    wreck_f: int = 0  # how long the wreck lies there afterwards (for the view)
    look: str = ""  # what the view draws
    # Comes down where that fighter stands when it is marked, not on the nearest spot
    # (someone jumping on you rather than something falling from where it hung).
    on_fighter: bool = False
    # It does not happen while one of these kits is in the fight (whoever sends it would
    # not send it at himself).
    not_with: tuple[str, ...] = ()

    @classmethod
    def from_data(cls, data: dict) -> DropDef:
        return cls(
            spots=tuple(Vec2(*spot) for spot in data.get("spots", [])),
            first_f=seconds_to_frames(data["first_s"]),
            every_f=seconds_to_frames(data["every_s"]),
            warning_f=seconds_to_frames(data["warning_s"]),
            radius=data["radius"],
            damage=data["damage"],
            hitstun_f=data["hitstun_f"],
            knockback=data.get("knockback", 0) / HZ,
            wreck_f=seconds_to_frames(data.get("wreck_s", 0)),
            look=data.get("look", ""),
            on_fighter=data.get("on_fighter", False),
            not_with=tuple(data.get("not_with", ())),
        )


@dataclass(frozen=True)
class TrapZoneDef:
    """A patch of floor that springs on whoever is knocked into it (spikes)."""

    rect: Rect
    damage: int
    hitstun_f: int
    knockback: float  # px/frame, thrown back out of the zone
    min_speed: float  # px/frame: a body knocked in at least this fast sets it off
    rearm_f: int  # it cannot spring again before this long
    spare_style: str = ""  # bodies of this kit style are not hurt
    look: str = ""

    @classmethod
    def from_data(cls, data: dict) -> TrapZoneDef:
        return cls(
            rect=Rect(*data["rect"]),
            damage=data["damage"],
            hitstun_f=data["hitstun_f"],
            knockback=data.get("knockback", 0) / HZ,
            min_speed=data.get("min_speed", 120) / HZ,
            rearm_f=seconds_to_frames(data.get("rearm_s", 1.0)),
            spare_style=data.get("spare_style", ""),
            look=data.get("look", ""),
        )


@dataclass(frozen=True)
class SurfaceDef:
    """A floor that does not grip (oil, ice, packed snow), or that drags at the feet
    (soft sand)."""

    rect: Rect | None  # None: the whole arena
    grip: float  # share of the wanted walking speed taken each step (1 = normal floor)
    slide: float  # multiplies the friction on a knocked-back body (below 1: slides further)
    pace: float = 1.0  # share of the walking speed a body keeps on it (below 1: it drags)
    spare_style: str = ""  # bodies of this kit style walk on it as on a normal floor
    look: str = ""

    @classmethod
    def from_data(cls, data: dict) -> SurfaceDef:
        rect = data.get("rect")
        return cls(
            rect=Rect(*rect) if rect is not None else None,
            grip=data.get("grip", 1.0),
            slide=data.get("slide", 1.0),
            pace=data.get("pace", 1.0),
            spare_style=data.get("spare_style", ""),
            look=data.get("look", ""),
        )


@dataclass(frozen=True)
class ExitDef:
    """A stretch of wall a body can be slammed through, into another arena."""

    rect: Rect  # a wall bounce inside this zone breaks through
    to: str  # the arena the fight goes on in

    @classmethod
    def from_data(cls, data: dict) -> ExitDef:
        return cls(rect=Rect(*data["rect"]), to=data["to"])


@dataclass(frozen=True)
class RoamerDef:
    """Something that walks the arena on its own and strikes whoever it reaches."""

    start: Vec2  # where it comes in
    hp: int  # beaten down to nothing, it is gone for a while
    speed: float  # px/frame
    reach: float  # how far in front of it its blow lands...
    radius: float  # ...and how wide
    body: float  # how big a target it is
    damage: int
    hitstun_f: int
    knockback: float  # px/frame
    windup_f: int  # it raises its weapon this long before the blow: the warning
    rest_f: int  # it waits this long after a blow
    first_f: int  # it comes in this far into the round
    banish_f: int  # beaten, it is gone this long, then comes back whole
    look: str = ""

    @classmethod
    def from_data(cls, data: dict) -> RoamerDef:
        return cls(
            start=Vec2(*data["start"]),
            hp=data["hp"],
            speed=data["speed"] / HZ,
            reach=data["reach"],
            radius=data["radius"],
            body=data.get("body", 12),
            damage=data["damage"],
            hitstun_f=data["hitstun_f"],
            knockback=data.get("knockback", 0) / HZ,
            windup_f=seconds_to_frames(data["windup_s"]),
            rest_f=seconds_to_frames(data["rest_s"]),
            first_f=seconds_to_frames(data.get("first_s", 0)),
            banish_f=seconds_to_frames(data["banish_s"]),
            look=data.get("look", ""),
        )


@dataclass(frozen=True)
class LurkerDef:
    """Something hidden in one spot of the arena that fights for one side: it is only
    there while one of `allies` fights, and it strikes the others, never them."""

    spot: Vec2  # where it hides
    hears: float  # a sound made this close to it wakes it
    radius: float  # how wide its blow lands
    allies: tuple[str, ...]  # the kits it belongs to
    warning_f: int  # the spot it marked churns this long before the blow
    rest_f: int  # it waits this long after a blow
    first_f: int  # it does nothing before this far into the round
    damage: int
    hitstun_f: int
    knockback: float  # px/frame, away from where it hides
    look: str = ""

    @classmethod
    def from_data(cls, data: dict) -> LurkerDef:
        return cls(
            spot=Vec2(*data["spot"]),
            hears=data["hears"],
            radius=data["radius"],
            allies=tuple(data["allies"]),
            warning_f=seconds_to_frames(data["warning_s"]),
            rest_f=seconds_to_frames(data["rest_s"]),
            first_f=seconds_to_frames(data.get("first_s", 0)),
            damage=data["damage"],
            hitstun_f=data["hitstun_f"],
            knockback=data.get("knockback", 0) / HZ,
            look=data.get("look", ""),
        )


@dataclass
class Lurker:
    """A lurker in play."""

    defn: LurkerDef
    rest: int = 0  # steps before it listens again
    target: Vec2 | None = None  # marked: where its blow will land
    countdown: int = 0  # steps until it does
    lash: int = 0  # steps the blow is shown (for the view)
    struck_at: Vec2 | None = None  # where the last blow landed (for the view)

    def __post_init__(self) -> None:
        self.rest = self.defn.first_f

    @property
    def warning(self) -> float:
        """0 when nothing is coming, rising to 1 the moment it strikes (for the view)."""
        if self.target is None or self.defn.warning_f <= 0:
            return 0.0
        return 1.0 - self.countdown / self.defn.warning_f


@dataclass
class Roamer:
    """A roamer in play."""

    defn: RoamerDef
    pos: Vec2 = field(default_factory=Vec2)
    hp: int = 0
    facing: Vec2 = field(default_factory=lambda: Vec2(1, 0))
    away: int = 0  # steps before it comes (in) back
    windup: int = 0  # steps left before its raised weapon comes down
    rest: int = 0
    swing: int = 0  # steps the blow is shown (for the view)
    flash: int = 0  # steps it shows a blow taken (for the view)
    struck_by: set = field(default_factory=set)  # the attacks that already hit it

    def __post_init__(self) -> None:
        self.away = self.defn.first_f
        self.pos = self.defn.start.copy()
        self.hp = self.defn.hp

    @property
    def present(self) -> bool:
        return self.away <= 0


@dataclass
class Drop:
    """A drop in play: when it falls next, and where its last wreck lies."""

    defn: DropDef
    countdown: int = 0  # steps until it lands
    spot: Vec2 | None = None  # marked while its shadow is on the floor
    turn: int = 0  # whose position it aims for next (it takes turns)
    wreck_at: Vec2 | None = None
    wreck_left: int = 0

    def __post_init__(self) -> None:
        self.countdown = self.defn.first_f

    @property
    def warning(self) -> float:
        """0 when nothing is coming, rising to 1 the moment it lands (for the view)."""
        if self.spot is None or self.defn.warning_f <= 0:
            return 0.0
        return 1.0 - self.countdown / self.defn.warning_f


@dataclass
class TrapZone:
    defn: TrapZoneDef
    rearm_left: int = 0
    sprung_left: int = 0  # frames the spikes stay up, for the view


@dataclass
class Hazards:
    """Everything the arena does on its own, for one round."""

    drops: list[Drop] = field(default_factory=list)
    zones: list[TrapZone] = field(default_factory=list)
    surfaces: tuple[SurfaceDef, ...] = ()
    exits: tuple[ExitDef, ...] = ()
    roamers: list[Roamer] = field(default_factory=list)
    lurkers: list[Lurker] = field(default_factory=list)

    @classmethod
    def build(
        cls,
        drops: tuple[DropDef, ...] = (),
        zones: tuple[TrapZoneDef, ...] = (),
        surfaces: tuple[SurfaceDef, ...] = (),
        exits: tuple[ExitDef, ...] = (),
        roamers: tuple[RoamerDef, ...] = (),
        lurkers: tuple[LurkerDef, ...] = (),
    ) -> Hazards:
        return cls(
            [Drop(d) for d in drops],
            [TrapZone(z) for z in zones],
            surfaces,
            exits,
            [Roamer(r) for r in roamers],
            [Lurker(lurker) for lurker in lurkers],
        )

    def pace_at(self, pos: Vec2, styles: frozenset[str]) -> float:
        return pace_of(self.surfaces, pos, styles)

    def grip_at(self, pos: Vec2, styles: frozenset[str]) -> tuple[float, float]:
        """(grip, slide) of the floor under `pos` for a body with these kit styles."""
        for surface in self.surfaces:
            if surface.spare_style and surface.spare_style in styles:
                continue
            if surface.rect is None or surface.rect.contains(pos):
                return surface.grip, surface.slide
        return 1.0, 1.0


def pace_of(surfaces, pos: Vec2, styles: frozenset[str]) -> float:
    """How much of its walking speed a body keeps on the floor under `pos`."""
    for surface in surfaces:
        if surface.spare_style and surface.spare_style in styles:
            continue
        if surface.rect is None or surface.rect.contains(pos):
            return surface.pace
    return 1.0


def parse_hazards(data: dict) -> tuple[tuple[DropDef, ...], tuple[TrapZoneDef, ...]]:
    """The `[[drops]]` and `[[trap_zones]]` tables of a stage file."""
    drops = tuple(DropDef.from_data(d) for d in data.get("drops", []))
    zones = tuple(TrapZoneDef.from_data(z) for z in data.get("trap_zones", []))
    for drop in drops:
        if not (drop.spots or drop.on_fighter) or drop.every_f <= drop.warning_f:
            raise ValueError(
                "a drop needs spots (or on_fighter), and to fall less often than it warns"
            )
    return drops, zones


def parse_roamers(data: dict) -> tuple[RoamerDef, ...]:
    return tuple(RoamerDef.from_data(r) for r in data.get("roamers", []))


def parse_lurkers(data: dict) -> tuple[LurkerDef, ...]:
    lurkers = tuple(LurkerDef.from_data(lurker) for lurker in data.get("lurkers", []))
    if any(not lurker.allies for lurker in lurkers):
        raise ValueError("a lurker belongs to someone: give it allies")
    return lurkers


def parse_exits(data: dict) -> tuple[ExitDef, ...]:
    return tuple(ExitDef.from_data(e) for e in data.get("exits", []))


def parse_surfaces(data: dict) -> tuple[SurfaceDef, ...]:
    surfaces = tuple(SurfaceDef.from_data(s) for s in data.get("surfaces", []))
    for surface in surfaces:
        if not 0 < surface.grip <= 1:
            raise ValueError("a surface's grip is a share: above 0, at most 1")
    return surfaces
