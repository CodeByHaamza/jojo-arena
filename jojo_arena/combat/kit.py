"""A fighter's moveset and stats, read from its character data file."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

from jojo_arena.combat.rules import HZ, per_frame
from jojo_arena.combat.status import KINDS
from jojo_arena.engine.data import load_toml, seconds_to_frames
from jojo_arena.engine.i18n import localized

# Input slots that start a move; the stance decides which move each slot maps to.
# "special" (or "heavy") pressed while a direction is held uses the "special_alt" (or
# "heavy_alt") move if there is one.
ATTACK_SLOTS = ("light", "heavy", "special")


@dataclass(frozen=True)
class ProjectileDef:
    speed: float  # px/frame
    radius: float
    damage: int
    lifetime_f: int
    hitstun_f: int
    knockback: float  # px/frame
    hitstop_f: int
    blockstun_f: int = 0  # 0 = derived from hitstun (rules)
    count: int = 1  # several projectiles at once...
    spread_deg: float = 0.0  # ...fanned out over this angle
    origin: str = "self"  # "self", or "ring": around the target, flying inward
    ring_radius: float = 0.0
    homing: float = 0.0  # radians per frame it turns toward the target (0 = straight)
    homing_delay_f: int = 0  # flies its own way this long before it starts to home in
    # Radians per frame it turns toward where its owner aims now (mouse or right stick):
    # steered in flight, while the owner keeps moving. Flies straight with no free aim.
    steer: float = 0.0
    # Acrobatics (Emperor's bullets): how far off its course it swings each way as it
    # flies (radians), each shot of a volley on its own beat; and whether it steers round
    # the props in its way instead of hitting them.
    weave: float = 0.0
    dodge: bool = False
    wall_bounce: bool = False  # what it hits rebounds off the walls
    bounces: int = 0  # times the shot itself comes off a wall and keeps going
    waves: int = 1  # volleys thrown one after the other...
    wave_every_f: int = 4  # ...this many frames apart (each volley offset a little)
    look: str = "orb"  # how the view draws it: "orb", "knife", "gem", "blade"
    # What the view's camera does with it: "" nothing, "frame" keeps it in sight with the
    # fighters, "follow" rides it to its target (a shot made to be watched).
    camera: str = ""
    sound: str = ""  # the effect played as each one is fired ("revolver"), if any
    returns: bool = False  # a boomerang: it comes back to its owner's hand
    explode_radius: float = 0.0  # a grenade: no hit on contact, it blows up when it runs out
    drag: float = 1.0  # speed kept each frame (below 1: it rolls to a stop)
    status: str = ""  # what it leaves on whoever it hits: "burn", "chill", "shock"
    status_f: int = 0
    hamon: bool = False  # it carries the Ripple itself (sunlight through a lens)
    drain: float = 0.0  # share of its damage given back to its owner as life
    fragile: bool = False  # a blow landed on its owner puts it out in mid-flight
    phasing: bool = False  # it passes through props as if they were not there
    bonus_status: str = ""  # hits harder for each level of this status on the target...
    bonus_per_level: float = 0.0  # ...by this share of its damage per level

    @classmethod
    def from_data(cls, data: dict) -> ProjectileDef:
        return cls(
            speed=per_frame(data["speed"]),
            radius=data["radius"],
            damage=data["damage"],
            lifetime_f=seconds_to_frames(data["lifetime_s"]),
            hitstun_f=data["hitstun_f"],
            knockback=per_frame(data.get("knockback", 0)),
            hitstop_f=data.get("hitstop_f", 3),
            blockstun_f=data.get("blockstun_f", 0),
            count=data.get("count", 1),
            spread_deg=data.get("spread_deg", 0.0),
            origin=data.get("origin", "self"),
            ring_radius=data.get("ring_radius", 0.0),
            homing=math.radians(data.get("homing_deg_s", 0.0)) / HZ,
            homing_delay_f=seconds_to_frames(data.get("homing_delay_s", 0)),
            steer=math.radians(data.get("steer_deg_s", 0.0)) / HZ,
            weave=math.radians(data.get("weave_deg", 0.0)),
            dodge=data.get("dodge", False),
            wall_bounce=data.get("wall_bounce", False),
            bounces=data.get("bounces", 0),
            waves=data.get("waves", 1),
            wave_every_f=data.get("wave_every_f", 4),
            look=data.get("look", "orb"),
            camera=data.get("camera", ""),
            sound=data.get("sound", ""),
            returns=data.get("returns", False),
            explode_radius=data.get("explode_radius", 0.0),
            status=data.get("status", ""),
            status_f=seconds_to_frames(data.get("status_s", 0)),
            hamon=data.get("hamon", False),
            drain=data.get("drain", 0.0),
            fragile=data.get("fragile", False),
            drag=data.get("drag", 1.0),
            bonus_status=data.get("bonus_status", ""),
            bonus_per_level=data.get("bonus_per_level", 0.0),
            phasing=data.get("phasing", False),
        )


@dataclass(frozen=True)
class TrapDef:
    """Something laid on the ground that fires on its own when the opponent comes close."""

    distance: float  # laid this far in front of the user (at_cursor: at most this far)
    radius: float  # trigger radius
    lifetime_f: int
    max_count: int  # the oldest disappears when one more is laid
    projectile: ProjectileDef  # what it fires at the opponent when triggered
    fragile: bool = False  # a blow landed on its owner pops it where it stands
    at_cursor: bool = False  # laid on the aimed point (mouse, right stick, held direction)
    pull: float = 0.0  # px/frame it draws the opponent toward itself...
    pull_range: float = 0.0  # ...from this far away

    @classmethod
    def from_data(cls, data: dict) -> TrapDef:
        return cls(
            distance=data.get("distance", 20),
            radius=data["radius"],
            lifetime_f=seconds_to_frames(data["lifetime_s"]),
            max_count=data.get("max_count", 3),
            projectile=ProjectileDef.from_data(data["projectile"]),
            fragile=data.get("fragile", False),
            at_cursor=data.get("at_cursor", False),
            pull=per_frame(data.get("pull", 0)),
            pull_range=data.get("pull_range", 0),
        )


@dataclass(frozen=True)
class DustDef:
    """Something a blow leaves on the floor a while - dust, or water raining down. Whoever
    is hidden from sight (`vanish`) and passes through it leaves a trail that shows them;
    with `heard`, whoever stands in it is heard by its owner, even standing still.

    It lies in front of the user, or where the blow lands for a move that strikes at the
    opponent's spot (`at_target`)."""

    distance: float  # scattered this far in front of the user
    radius: float
    lifetime_f: int
    reveal_f: int  # a hidden body found in it stays seen this long after it leaves
    heard: bool = False  # a body in it gives itself away to one who aims by ear
    look: str = "sand"  # how it is drawn: "sand", "rain"

    @classmethod
    def from_data(cls, data: dict) -> DustDef:
        return cls(
            distance=data.get("distance", 20),
            radius=data["radius"],
            lifetime_f=seconds_to_frames(data["lifetime_s"]),
            reveal_f=seconds_to_frames(data.get("reveal_s", 0.3)),
            heard=data.get("heard", False),
            look=data.get("look", "sand"),
        )


@dataclass(frozen=True)
class WebDef:
    """Threads stretched over the whole arena: touching one fires at the toucher."""

    columns: int  # anchor points across...
    rows: int  # ...and down the arena
    margin: float  # px kept clear of the walls
    lifetime_f: int
    rearm_f: int  # after firing, the web waits this long before firing again
    touch_radius: float  # how close to a thread counts as touching it
    projectile: ProjectileDef  # fired from the two anchors nearest to the toucher

    @classmethod
    def from_data(cls, data: dict) -> WebDef:
        return cls(
            columns=data.get("columns", 4),
            rows=data.get("rows", 3),
            margin=data.get("margin", 30),
            lifetime_f=seconds_to_frames(data["lifetime_s"]),
            rearm_f=seconds_to_frames(data.get("rearm_s", 0.6)),
            touch_radius=data.get("touch_radius", 6),
            projectile=ProjectileDef.from_data(data["projectile"]),
        )


@dataclass(frozen=True)
class BuffDef:
    """A temporary state started by a move (e.g. dropping armor for speed)."""

    duration_f: int
    speed_mult: float = 1.0
    damage_dealt_mult: float = 1.0
    damage_taken_mult: float = 1.0
    afterimages: bool = False
    heal_per_s: float = 0.0  # life regained per second while it lasts
    # A charge: the next move that has a `boosted` version comes out as that version, and
    # that spends the buff.
    charge: bool = False

    @classmethod
    def from_data(cls, data: dict) -> BuffDef:
        return cls(
            duration_f=seconds_to_frames(data["duration_s"]),
            speed_mult=data.get("speed_mult", 1.0),
            damage_dealt_mult=data.get("damage_dealt_mult", 1.0),
            damage_taken_mult=data.get("damage_taken_mult", 1.0),
            afterimages=data.get("afterimages", False),
            heal_per_s=data.get("heal_per_s", 0.0),
            charge=data.get("charge", False),
        )


@dataclass(frozen=True)
class MoveDef:
    name: str
    startup_f: int
    active_f: int
    recovery_f: int
    damage: int = 0
    reach: float = 0.0  # hitbox center, in front of the body
    radius: float = 0.0  # hitbox radius (0 = no melee hitbox)
    shape: str = "circle"  # "circle" at `reach`, or "line": from the body out to `reach`
    hitstun_f: int = 0
    blockstun_f: int = 0  # 0 = derived from hitstun (rules)
    knockback: float = 0.0  # px/frame
    hitstop_f: int = 0
    wall_bounce: bool = False
    cancel_on_hit: tuple[str, ...] = ()
    anim: str = ""
    projectile: ProjectileDef | None = None
    invincible_f: int = 0  # first frames of the move that cannot be hit
    clashable: bool = True  # can start a clash against another clashable attack
    hits: int = 1  # rush: the hitbox can hit this many times...
    hit_every_f: int = 0  # ...once every this many frames
    last_knockback: float | None = None  # px/frame, for the last hit of a rush
    last_damage: int | None = None  # damage of the last hit of a rush (the finisher)
    last_wall_bounce: bool = False
    lunge: float = 0.0  # px/frame forward during startup and active frames
    pull: float = 0.0  # px/frame the opponent is dragged toward the user while active
    pull_range: float = 0.0  # px: how far the suction reaches (0 = reach + radius)
    at_target: bool = False  # the hitbox lands where the opponent stood at the start
    unblockable: bool = False  # grabs
    drain: float = 0.0  # share of the damage dealt that heals the attacker
    cooldown_f: int = 0  # cannot be used again for this long
    time_stop_f: int = 0  # stops time for this long...
    time_stop_at: str = "active"  # ...from the first "active" frame, or from the "start"
    trap: TrapDef | None = None
    dust: DustDef | None = None  # scattered on the floor when it strikes
    disarm_f: int = 0  # the Stand's own moves are unavailable this long afterwards
    buff: str = ""  # name of a buff (kit [buffs]) started by this move
    boosted: str = ""  # with a charge (buff with `charge`) on, this move comes out instead
    chain: str = ""  # the same button, once this connects, continues into this move
    # ...or a choice of buttons, each leading somewhere else (Lisa Lisa's Ripple Chain).
    # Pairs, not a dict: a move is frozen and used as a key (cooldowns), so it must hash.
    chains: tuple[tuple[str, str], ...] = ()
    # Cutscene: when this move lands ("hit") or as soon as it starts ("start"), the fight
    # holds for a cutscene of `cinematic_f` frames, then the finishing blow lands.
    cinematic: str = ""  # which cutscene the view plays
    cinematic_f: int = 0
    cinematic_at: str = "hit"
    finish_damage: int = 0
    finish_hitstun_f: int = 0
    finish_knockback: float = 0.0  # px/frame
    finish_wall_bounce: bool = False
    finish_drain: float = 0.0  # share of the finish damage drained back as life
    web: WebDef | None = None  # threads laid over the arena once the cutscene ends
    counter: str = ""  # struck in melee while active: answer at once with this move
    leap: float = 0.0  # px: during startup, travel up to this far...
    leap_to: str = "target"  # ...toward the opponent ("target") or the aimed point ("cursor")
    leap_height: float = 0.0  # px: height of the jump arc, for the view (0 = slide)
    armor: int = 0  # hits taken without flinching during startup and active frames
    # A blow absorbed by that armor during the startup lets the attack go at once.
    armor_release: bool = False
    possess_f: int = 0  # on a clean hit, the user steers the opponent's walk this long
    # On a clean hit, the user's whole body slips inside the opponent's: hidden in there
    # for this long, it walks them about and eats them (`inside_dps`, `drain` of it).
    infiltrate_f: int = 0
    inside_dps: float = 0.0
    burrow: bool = False  # the view: the user travels under the floor through its startup
    # A lunge steered by hand: through startup and active frames it goes where the player
    # pushes (the held direction), not only where it was aimed when it began.
    steer: bool = False
    # Through startup and active frames the user is gone from sight and from reach: not
    # drawn (a faint shimmer at most) and untouchable. It reappears for its recovery.
    vanish: bool = False
    # Solid things in the user's way are destroyed rather than stopping it.
    erase: bool = False
    # Used, it finds an opponent hidden from sight (`vanish`): for this long, they are
    # seen and can be struck again.
    reveal_f: int = 0
    guard_damage: float = 1.0  # multiplies the guard gauge damage when blocked
    stand_flash: bool = False  # the Stand appears for this move even when called back
    fx: str = ""  # drawn while active: "limb", "tentacle" or "blade" out to `reach`
    hamon: bool = False  # always a Hamon attack (the supers of Hamon users)
    hamon_cost: int = 0  # Hamon spent, when there is enough, to boost the move
    hamon_mult: float = 0.0  # damage of the boosted move (0: the rules' boost_mult)
    hamon_unblockable: bool = False  # boosted, it goes through the guard
    blood_cost: int = 0  # vampires: the move needs and spends this much blood
    hp_cost: int = 0  # the user tears itself up to do it: it needs, and pays, this much life
    freeze_f: int = 0  # the blow freezes the opponent solid this long (Vaporization Freezing)
    status: str = ""  # left on the opponent afterwards: "burn", "chill", "shock"
    status_f: int = 0
    cage_f: int = 0  # on a clean hit, a ring of chains closes around both this long
    cage_radius: float = 0.0
    detonate: bool = False  # sets off every trap and grenade the user has laid
    reflect: bool = False  # while active, projectiles that reach the user fly back
    bonus_status: str = ""  # hits harder for each level of this status on the target...
    bonus_per_level: float = 0.0  # ...by this share of its damage per level
    shout: str = ""  # written on screen when used (each hit of a rush: "ORA", "MUDA")
    label: str = ""  # display name in the move list
    info: str = ""  # one-line description in the move list

    @property
    def total_f(self) -> int:
        return self.startup_f + self.active_f + self.recovery_f

    def chain_for(self, slot: str) -> str:
        """The move this one continues into when `slot` is pressed after it connects."""
        for button, name in self.chains:
            if button == slot:
                return name
        return ""

    @classmethod
    def from_data(cls, name: str, data: dict) -> MoveDef:
        projectile = data.get("projectile")
        trap = data.get("trap")
        last_knockback = data.get("last_knockback")
        return cls(
            name=name,
            startup_f=data["startup_f"],
            active_f=data["active_f"],
            recovery_f=data["recovery_f"],
            damage=data.get("damage", 0),
            reach=data.get("reach", 0.0),
            radius=data.get("radius", 0.0),
            shape=data.get("shape", "circle"),
            hitstun_f=data.get("hitstun_f", 0),
            blockstun_f=data.get("blockstun_f", 0),
            knockback=per_frame(data.get("knockback", 0)),
            hitstop_f=data.get("hitstop_f", 0),
            wall_bounce=data.get("wall_bounce", False),
            cancel_on_hit=tuple(data.get("cancel_on_hit", ())),
            anim=data.get("anim", name),
            projectile=ProjectileDef.from_data(projectile) if projectile else None,
            invincible_f=data.get("invincible_f", 0),
            clashable=data.get("clashable", data.get("radius", 0) > 0),
            hits=data.get("hits", 1),
            hit_every_f=data.get("hit_every_f", 0),
            last_knockback=per_frame(last_knockback) if last_knockback is not None else None,
            last_wall_bounce=data.get("last_wall_bounce", False),
            last_damage=data.get("last_damage"),
            lunge=per_frame(data.get("lunge", 0)),
            pull=per_frame(data.get("pull", 0)),
            pull_range=data.get("pull_range", 0.0),
            at_target=data.get("at_target", False),
            unblockable=data.get("unblockable", False),
            drain=data.get("drain", 0.0),
            cooldown_f=seconds_to_frames(data.get("cooldown_s", 0)),
            time_stop_f=seconds_to_frames(data.get("time_stop_s", 0)),
            time_stop_at=data.get("time_stop_at", "active"),
            trap=TrapDef.from_data(trap) if trap else None,
            dust=DustDef.from_data(data["dust"]) if "dust" in data else None,
            disarm_f=seconds_to_frames(data.get("disarm_s", 0)),
            buff=data.get("buff", ""),
            boosted=data.get("boosted", ""),
            chain=data.get("chain", ""),
            chains=tuple(sorted(data.get("chains", {}).items())),
            cinematic=data.get("cinematic", ""),
            cinematic_f=seconds_to_frames(data.get("cinematic_s", 0)),
            cinematic_at=data.get("cinematic_at", "hit"),
            finish_damage=data.get("finish_damage", 0),
            finish_hitstun_f=data.get("finish_hitstun_f", 40),
            finish_knockback=per_frame(data.get("finish_knockback", 0)),
            finish_wall_bounce=data.get("finish_wall_bounce", False),
            web=WebDef.from_data(data["web"]) if "web" in data else None,
            counter=data.get("counter", ""),
            leap=data.get("leap", 0.0),
            leap_to=data.get("leap_to", "target"),
            leap_height=data.get("leap_height", 0.0),
            armor=data.get("armor", 0),
            armor_release=data.get("armor_release", False),
            possess_f=seconds_to_frames(data.get("possess_s", 0)),
            infiltrate_f=seconds_to_frames(data.get("infiltrate_s", 0)),
            inside_dps=data.get("inside_dps", 0.0),
            burrow=data.get("burrow", False),
            steer=data.get("steer", False),
            vanish=data.get("vanish", False),
            erase=data.get("erase", False),
            reveal_f=seconds_to_frames(data.get("reveal_s", 0)),
            bonus_status=data.get("bonus_status", ""),
            bonus_per_level=data.get("bonus_per_level", 0.0),
            guard_damage=data.get("guard_damage", 1.0),
            stand_flash=data.get("stand_flash", False),
            fx=data.get("fx", ""),
            hamon=data.get("hamon", False),
            hamon_cost=data.get("hamon_cost", 0),
            hamon_mult=data.get("hamon_mult", 0.0),
            hamon_unblockable=data.get("hamon_unblockable", False),
            blood_cost=data.get("blood_cost", 0),
            hp_cost=data.get("hp_cost", 0),
            freeze_f=data.get("freeze_f", 0),
            status=data.get("status", ""),
            status_f=seconds_to_frames(data.get("status_s", 0)),
            cage_f=seconds_to_frames(data.get("cage_s", 0)),
            cage_radius=data.get("cage_radius", 0.0),
            detonate=data.get("detonate", False),
            reflect=data.get("reflect", False),
            finish_drain=data.get("finish_drain", 0.0),
            shout=localized(data, "shout"),
            label=localized(data, "label"),
            info=localized(data, "info"),
        )


@dataclass(frozen=True)
class AwakeningDef:
    """What the Power Up key does for a character who has one.

    It is one way, and once per round: the fighter moves into `stance` for good (when it
    names one), the style key can no longer take them out of it, and `sun_immune` says
    whether daylight still means anything to them afterwards. An awakening may also leave
    the moves as they are and change the fighter instead: stopped time that lasts longer,
    wounds that close on their own. `needs_fed_on` makes it wait until the fighter has
    drunk the blood of an opponent carrying that tag (DIO and a Joestar).
    """

    stance: str
    hh_cost: float
    charge_f: int = 0  # frames of standing still before it takes
    vulnerable_mult: float = 1.0  # damage taken while charging
    break_hitstun_f: int = 0  # a blow with at least this much hitstun breaks the charge
    refund: float = 0.5  # share of the cost given back when it is broken
    cinematic: str = ""  # cutscene played the moment it lands
    cinematic_f: int = 0
    sun_immune: bool = False
    label: str = ""  # what the HUD calls it while it is ready
    time_stop_bonus_f: int = 0  # every time stop of theirs lasts this much longer
    regen_per_f: float = 0.0  # life closing back, per frame, blood or not
    needs_fed_on: str = ""  # a tag: only once they have drained someone carrying it
    needs_stopped_time_f: int = 0  # only once caught this long in an opponent's stopped time
    flourish: str = "mask"  # what the view draws as it lands: "mask" or "aura"
    info: str = ""  # one line in the move list: when it opens, what it changes

    @classmethod
    def from_data(cls, data: dict, hh_bar: float) -> AwakeningDef:
        if "stance" not in data and not (data.get("time_stop_bonus_s") or data.get("regen_per_s")):
            raise ValueError("an awakening needs a stance or an effect of its own")
        return cls(
            stance=data.get("stance", ""),
            hh_cost=data.get("bars", 2) * hh_bar,
            charge_f=seconds_to_frames(data.get("charge_s", 0)),
            vulnerable_mult=data.get("vulnerable_mult", 1.0),
            break_hitstun_f=data.get("break_hitstun_f", 0),
            refund=data.get("refund", 0.5),
            cinematic=data.get("cinematic", ""),
            cinematic_f=seconds_to_frames(data.get("cinematic_s", 0)),
            sun_immune=data.get("sun_immune", False),
            label=localized(data, "label"),
            time_stop_bonus_f=seconds_to_frames(data.get("time_stop_bonus_s", 0)),
            regen_per_f=data.get("regen_per_s", 0.0) / HZ,
            needs_fed_on=data.get("needs_fed_on", ""),
            needs_stopped_time_f=seconds_to_frames(data.get("needs_stopped_time_s", 0)),
            flourish=data.get("flourish", "mask"),
            info=localized(data, "info"),
        )


@dataclass(frozen=True)
class Stance:
    moves: dict[str, MoveDef]
    walk_speed_mult: float = 1.0


@dataclass(frozen=True)
class PassiveDef:
    """Always on, against an opponent whose kit carries a tag (`vs_tag`)."""

    vs_tag: str
    damage_dealt_mult: float = 1.0
    hh_gain_mult: float = 1.0  # Heart Heat gained

    @classmethod
    def from_data(cls, data: dict) -> PassiveDef:
        return cls(
            vs_tag=data["vs_tag"],
            damage_dealt_mult=data.get("damage_dealt_mult", 1.0),
            hh_gain_mult=data.get("hh_gain_mult", 1.0),
        )


@dataclass(frozen=True)
class Kit:
    id: str
    name: str
    max_hp: int
    walk_speed: float | None  # px/frame, None = rules default
    style: str
    style_params: dict = field(default_factory=dict)
    stances: dict[str, Stance] = field(default_factory=dict)
    shared_moves: dict[str, MoveDef] = field(default_factory=dict)  # same in every stance
    buffs: dict[str, BuffDef] = field(default_factory=dict)
    stance_labels: dict[str, str] = field(default_factory=dict)  # move list headings
    stance_tags: dict[str, str] = field(default_factory=dict)  # short name for the HUD
    awakening: AwakeningDef | None = None  # what the Power Up key turns them into

    @property
    def styles(self) -> frozenset[str]:
        """Every style the fighter has: its own, and the Ripple too for one whose style
        says `breath = true` (a Stand user who still breathes it)."""
        extra = {"hamon"} if self.style_params.get("breath") else set()
        return frozenset({self.style} | extra)

    @property
    def breathes(self) -> bool:
        """Has the Hamon gauge: fills it by breathing, spends it on `hamon_cost`."""
        return "hamon" in self.styles

    strength: float = 1.0  # the Stand's raw power: how fast and hard it throws props
    prop_hold: str = "hands"  # "hair": his hair carries and swings what he picks up
    nature: str = "human"  # "vampire", "pillar_man"...: what Hamon burns
    tags: frozenset[str] = frozenset()  # free words other kits' passives can look for
    # Blind, it aims by ear: where the opponent was when it last made a sound (walking,
    # dashing, striking, struck). Standing still, or only guarding, fools it.
    hears: bool = False
    # A status ("burn") whose blows and shots reach its Stand away under remote control
    # and wound the user through it (a Stand of water, and fire).
    stand_weak_to: str = ""
    # It learns: each blow it takes is remembered, and, free to move, it parries a blow it
    # has taken before; each new one makes it stronger (`learn_damage`) and faster
    # (`learn_speed`), up to `learn_max` blows remembered.
    learns: bool = False
    learn_damage: float = 0.0
    learn_speed: float = 0.0
    learn_max: int = 8
    learn_stun_f: int = 0  # a blow it parries leaves the attacker staggered this long
    passive: PassiveDef | None = None
    pose_heal_per_s: float = 0.0  # posing heals this much life per second
    pose_counter: str = ""  # posing a moment, the next blow is answered with this move
    pose_counter_ready_f: int = 20  # posing this long arms the pose counter

    @property
    def base_stance_name(self) -> str:
        return next(iter(self.stances))

    def move(self, stance: str, slot: str) -> MoveDef | None:
        return self.stances[stance].moves.get(slot) or self.shared_moves.get(slot)

    def all_moves(self) -> list[MoveDef]:
        moves = list(self.shared_moves.values())
        for stance in self.stances.values():
            moves += stance.moves.values()
        return moves

    @property
    def time_stopper(self) -> bool:
        """Can stop time (matters when caught in another time stopper's stopped time)."""
        return any(move.time_stop_f > 0 for move in self.all_moves())


def _projectile_status(move: MoveDef) -> tuple[tuple[str, int], ...]:
    """The statuses a move's projectiles carry, wherever they come from."""
    shots = [move.projectile]
    if move.trap is not None:
        shots.append(move.trap.projectile)
    return tuple((s.status, s.status_f) for s in shots if s is not None)


def load_kit(path: Path, hh_bar: float = 100.0) -> Kit:
    return parse_kit(load_toml(path), path.stem, path.name, hh_bar)


def parse_kit(data: dict, kit_id: str, source: str = "kit", hh_bar: float = 100.0) -> Kit:
    """Build a kit from its data (the content of a kit file); `source` names it in errors."""
    stances = {
        name: Stance(
            moves={slot: MoveDef.from_data(slot, m) for slot, m in stance["moves"].items()},
            walk_speed_mult=stance.get("walk_speed_mult", 1.0),
        )
        for name, stance in data["stances"].items()
    }
    shared = {slot: MoveDef.from_data(slot, m) for slot, m in data.get("moves", {}).items()}
    buffs = {name: BuffDef.from_data(b) for name, b in data.get("buffs", {}).items()}
    for stance_name, stance in stances.items():
        for move in [*stance.moves.values(), *shared.values()]:
            for link in (move.chain, move.counter, move.boosted, *(n for _, n in move.chains)):
                if link and link not in stance.moves and link not in shared:
                    raise ValueError(
                        f"{source}: move '{move.name}' leads to unknown move '{link}' "
                        f"in stance '{stance_name}'"
                    )
    for move in [*shared.values(), *(m for s in stances.values() for m in s.moves.values())]:
        if move.buff and move.buff not in buffs:
            raise ValueError(f"{source}: move '{move.name}' uses unknown buff '{move.buff}'")
        for status, frames in ((move.status, move.status_f), *_projectile_status(move)):
            if status and status not in KINDS:
                raise ValueError(f"{source}: move '{move.name}' has unknown status '{status}'")
            if status and frames <= 0:
                raise ValueError(f"{source}: move '{move.name}' sets a status with no status_s")
        if move.leap_to not in ("target", "cursor"):
            raise ValueError(f"{source}: move '{move.name}' has unknown leap_to")
        if move.cinematic and (move.cinematic_f <= 0 or move.cinematic_at not in ("hit", "start")):
            raise ValueError(f"{source}: move '{move.name}' needs cinematic_s and cinematic_at")
    pose_counter = data.get("pose_counter", "")
    if pose_counter and not all(
        pose_counter in s.moves or pose_counter in shared for s in stances.values()
    ):
        raise ValueError(f"{source}: pose_counter leads to unknown move '{pose_counter}'")
    awakening = None
    if "awakening" in data:
        awakening = AwakeningDef.from_data(data["awakening"], hh_bar)
        if awakening.stance and awakening.stance not in stances:
            raise ValueError(f"{source}: awakening leads to unknown stance '{awakening.stance}'")
    walk = data.get("walk_speed")
    style = data.get("style", "none")
    style_name, style_params = (style, {}) if isinstance(style, str) else (style["type"], style)
    return Kit(
        id=kit_id,
        strength=data.get("strength", 1.0),
        prop_hold=data.get("prop_hold", "hands"),
        nature=data.get("nature", "human"),
        tags=frozenset(data.get("tags", ())),
        hears=data.get("hears", False),
        stand_weak_to=data.get("stand_weak_to", ""),
        learns="learn" in data,
        learn_damage=data.get("learn", {}).get("damage", 0.0),
        learn_speed=data.get("learn", {}).get("speed", 0.0),
        learn_max=data.get("learn", {}).get("max", 8),
        learn_stun_f=seconds_to_frames(data.get("learn", {}).get("stun_s", 0)),
        passive=PassiveDef.from_data(data["passive"]) if "passive" in data else None,
        pose_heal_per_s=data.get("pose_heal_per_s", 0.0),
        pose_counter=pose_counter,
        pose_counter_ready_f=round(data.get("pose_counter_ready_s", 0.33) * HZ),
        name=data["name"],
        max_hp=data.get("max_hp", 1000),
        walk_speed=per_frame(walk) if walk else None,
        style=style_name,
        style_params=style_params,
        stances=stances,
        shared_moves=shared,
        buffs=buffs,
        stance_labels={
            name: localized(stance, "label", name.upper())
            for name, stance in data["stances"].items()
        },
        awakening=awakening,
        stance_tags={
            name: localized(stance, "tag", "")
            for name, stance in data["stances"].items()
            if localized(stance, "tag", "")
        },
    )
