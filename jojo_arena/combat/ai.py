"""The computer opponent of the "Versus the computer" and Arcade modes.

It reads the fight a few frames late (its reaction time), keeps the distance its kit
likes, guards or dodges what it sees coming, punishes moves that miss, follows its
chains when they land, and spends its gauges. It also plays what makes each kit its own:
it stops time and strikes in it, awakens when it has the room, waits for a blow with a
counter, sends its Stand away, throws what lies in the arena. Like a player, it only
produces InputFrames: it can never do what a pad could not, nor see who is hidden.
"""

from __future__ import annotations

import random
from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass

from jojo_arena.combat.arena import Obstacle
from jojo_arena.combat.fighter import Fighter, State
from jojo_arena.combat.kit import MoveDef
from jojo_arena.engine.actions import InputFrame, quantize_8
from jojo_arena.engine.geometry import Vec2


@dataclass(frozen=True)
class Level:
    """How well the computer plays."""

    reaction_f: int  # frames before it sees what the opponent does
    defend: float  # chance to guard or dodge an attack it sees coming
    punish: float  # chance to strike back at a move that missed
    combo: float  # chance to press again when a chain blow lands
    aggression: float  # chance per frame to attack when in range
    mash: float  # chance per frame to press a button in a rush duel
    supers: bool  # spends Heart Heat on supers
    wits: float  # how readily it plays its kit's own tricks: stopped time, awakening...


LEVELS = (
    Level(
        reaction_f=20,
        defend=0.15,
        punish=0.2,
        combo=0.3,
        aggression=0.05,
        mash=0.30,
        supers=False,
        wits=0.3,
    ),
    Level(
        reaction_f=12,
        defend=0.40,
        punish=0.5,
        combo=0.6,
        aggression=0.09,
        mash=0.45,
        supers=True,
        wits=0.55,
    ),
    Level(
        reaction_f=7,
        defend=0.65,
        punish=0.8,
        combo=0.85,
        aggression=0.13,
        mash=0.60,
        supers=True,
        wits=0.8,
    ),
    Level(
        reaction_f=4,
        defend=0.85,
        punish=0.95,
        combo=1.0,
        aggression=0.18,
        mash=0.75,
        supers=True,
        wits=1.0,
    ),
)

SLOTS = ("light", "heavy", "special")

# How it plays the tricks of a kit. Chances are per step, at full wits.
STOP_RANGE, STOP_CHANCE = 150.0, 0.05  # stopping time: near enough to reach them in it
# A long awakening leaves it wide open: the longer, the more room it wants (px per step).
AWAKEN_ROOM, AWAKEN_ROOM_MAX, AWAKEN_CHANCE = 0.9, 200.0, 0.05
AWAKEN_AGAIN_F = 600  # broken once, it does not try again at once
BUFF_CHANCE = 0.008
STYLE_MOVE_CHANCE = 0.06  # few steps are free ones: at each, now or never
FREEZE_RANGE, FREEZE_CHANCE = 110.0, 0.04  # the freezing stance: to touch, not to wait
COUNTER_CHANCE = 0.3  # instead of guarding, when a blow is coming
CANCEL_CHANCE = 0.25  # of cancelling a blow that left it open
SEND_RANGE, SEND_CHANCE = 100.0, 0.02  # sending the Stand away
SENT_F, BODY_ALARM = 300, 55.0  # it comes back after this long, or if they reach the body
FETCH_RANGE, FETCH_CHANCE, FETCH_F = 80.0, 0.006, 70  # going for a prop
THROW_RANGE, THROW_CHANCE = 190.0, 0.08
FAR = 100.0  # a move that reaches further strikes from afar
POKE = (0.15, 0.15, 0.5, 1.0)  # readiness to strike from afar, by number of such moves
STALE = 0.25  # weight of the blow that just failed, next to the others
HIDDEN_DODGE = 0.03  # an opponent gone from sight: do not stay in one place


@dataclass
class Seen:
    """What the computer saw of its opponent, some frames ago."""

    pos: Vec2
    attacking: bool
    active: bool
    recovering: bool
    vulnerable: bool
    reach: float
    hidden: bool = False  # gone from sight: `pos` is where it was last seen


def move_reach(move: MoveDef) -> float:
    """How far a move threatens, in px from the user's body."""
    # A blow that also leaves a trap behind (a drum swung, then its puddle) reaches as
    # far as the blow: only a move that is nothing but a trap is laid from anywhere.
    lays_only = move.trap is not None and not (move.radius > 0 and move.damage > 0)
    if move.projectile is not None or lays_only:
        return 260.0
    if move.at_target:
        # It lands where the opponent stands - but no further out than its `reach`, when
        # it has one (Bruford's hair from below lands 70 px away at most).
        return move.reach + move.radius if move.reach > 0 else 260.0
    if move.leap:
        # A leap that strikes threatens where it lands; one that only carries the user
        # away (a grapple, a pull on a vine) is a way out, not a blow.
        return move.leap + move.radius if move.radius or move.damage else 0.0
    if move.time_stop_f or move.buff or (move.radius == 0 and move.reach == 0):
        return 0.0  # not a blow: time stop, buff...
    return move.reach + move.radius + move.lunge * max(1, move.startup_f) * 0.5


class CpuPlayer:
    def __init__(self, level: int, seed: int = 1) -> None:
        self.level = LEVELS[max(0, min(level, len(LEVELS) - 1))]
        self.rng = random.Random(seed)
        self.memory: deque[Seen] = deque(maxlen=self.level.reaction_f + 1)
        self.guard_f = 0
        self.breath_f = 0
        self.strafe = 0.0
        self.send_f = 0  # steps left of holding the key that sends the Stand away
        self.sent_f = 0  # steps the Stand has been away
        self.fetch: Obstacle | None = None  # the prop it is walking to
        self.fetch_f = 0
        self.awaken_wait = 0
        self.stale: tuple[str, bool] | None = None  # the button that just failed

    # Seeing --------------------------------------------------------------------------

    def _see(self, foe: Fighter) -> Seen:
        if foe.vanished and self.memory:
            return Seen(self.memory[-1].pos.copy(), False, False, False, False, 0.0, hidden=True)
        attack = foe.attack
        attacking = foe.state == State.ATTACK and attack is not None
        reach = move_reach(attack.move) if attacking else 0.0
        return Seen(
            pos=foe.pos.copy(),
            attacking=attacking,
            active=attacking and attack.phase <= 1,
            recovering=attacking and attack.phase == 2 and not attack.connected,
            vulnerable=foe.state in (State.POSE, State.BREATHE, State.GUARD_BROKEN, State.AWAKENING)
            or foe.remote,
            reach=reach,
        )

    def _seen(self) -> Seen:
        return self.memory[0]  # the oldest memory: what it has had time to react to

    # Choosing ------------------------------------------------------------------------

    def _best_slot(self, me: Fighter, distance: float, ranged: bool) -> tuple[str, bool] | None:
        """A button (and whether to hold a direction for the variant) whose move reaches."""
        options = []
        for slot in SLOTS:
            for variant in (False, True):
                move = self._move(me, slot, variant)
                if move is None:
                    continue
                reach = move_reach(move)
                if reach <= 0 or move.counter:
                    continue
                long = reach > 60
                if reach + 6 >= distance and (long == ranged or not ranged):
                    options.append((slot, variant, reach))
        if not options:
            return None
        # What just failed is no longer a surprise: another blow, if there is one.
        weights = [STALE if (s, v) == self.stale else 1.0 for s, v, _ in options]
        slot, variant, _ = self.rng.choices(options, weights)[0]
        return slot, variant

    def _watch_own_blow(self, me: Fighter) -> None:
        """Remember the last button whose blow was guarded or hit nothing."""
        attack = me.attack
        if attack is None or attack.phase != 2 or attack.slot not in SLOTS:
            return
        button = (attack.slot, attack.move == self._variant_of(me, attack.slot))
        if not attack.connected:
            self.stale = button
        elif self.stale == button:
            self.stale = None

    @staticmethod
    def _variant_of(me: Fighter, slot: str) -> MoveDef | None:
        stance = me.kit.stances.get(me.stance)
        return stance.moves.get(f"{slot}_alt") if stance else None

    def _super_counters(self, me: Fighter) -> bool:
        """The super the meter would buy right now is a counter: it waits for a blow."""
        if me.hh < me.rules.hha_cost:
            return False
        slot = "gha" if me.hh >= me.rules.gha_cost else "hha"
        move = me.kit.move(me.stance, slot)
        return move is not None and bool(move.counter)

    def _move(self, me: Fighter, slot: str, variant: bool) -> MoveDef | None:
        stance = me.kit.stances.get(me.stance)
        if stance is None:
            return None
        move = stance.moves.get(f"{slot}_alt") if variant else stance.moves.get(slot)
        if move is None or me.cooldowns.get(move, 0) > 0 or move.blood_cost > me.blood:
            return None
        return move

    def _slot_for(self, me: Fighter, wanted) -> tuple[str, bool] | None:
        """The button of the first ready move that `wanted` says yes to."""
        for slot in SLOTS:
            for variant in (False, True):
                move = self._move(me, slot, variant)
                if move is not None and me.can_pay(move) and wanted(move):
                    return slot, variant
        return None

    @staticmethod
    def _press(slot: str, variant: bool, toward: Vec2) -> InputFrame:
        way = quantize_8(toward.x, toward.y, 0.1) if variant else (0.0, 0.0)
        return InputFrame(way, frozenset(), {slot: 1})

    def _saves_up(self, me: Fighter) -> bool:
        """Its awakening is open but for the bars: it keeps them for it."""
        return me.awakening_open and self.awaken_wait == 0

    @staticmethod
    def _far_moves(me: Fighter) -> int:
        """How many moves of this stance strike from afar, ready or not."""
        stance = me.kit.stances.get(me.stance)
        names = [f"{slot}{variant}" for slot in SLOTS for variant in ("", "_alt")]
        moves = [stance.moves.get(name) for name in names] if stance else []
        return sum(1 for m in moves if m and not m.counter and move_reach(m) > FAR)

    @staticmethod
    def _likes_range(far_moves: int) -> float:
        """The distance the stance prefers: far for zoners, close for brawlers."""
        return 110.0 if far_moves >= len(POKE) - 1 else 26.0

    # Playing -------------------------------------------------------------------------

    def think(self, me: Fighter, foe: Fighter, props: Sequence[Obstacle] = ()) -> InputFrame:
        """This step's input. `props`: what lies in the arena, for it to pick up."""
        rng, level = self.rng, self.level
        if me.state == State.AWAKENING:
            self.awaken_wait = AWAKEN_AGAIN_F
        self.awaken_wait = max(0, self.awaken_wait - 1)
        self.memory.append(self._see(foe))
        self._watch_own_blow(me)
        if me.state == State.CLASH:
            return InputFrame(press_counts={"light": 1} if rng.random() < level.mash else {})
        seen = self._seen()
        offset = seen.pos - me.pos
        distance = offset.length()
        toward = offset.normalized() if distance > 0 else me.facing
        presses: dict[str, int] = {}
        held: set[str] = set()
        move = (0.0, 0.0)

        if me.remote:
            return self._steer_stand(me, seen, distance)
        self.sent_f = 0
        if foe.frozen and not me.frozen:
            return self._in_stopped_time(me, foe)

        # Defense: an attack coming that will reach.
        threat = seen.active and distance < seen.reach + 10
        if self.guard_f:
            self.guard_f -= 1
            return InputFrame((0.0, 0.0), frozenset({"guard"}), {})
        if threat and me.can_act() and rng.random() < level.defend:
            self.send_f = 0
            counter = self._slot_for(me, lambda m: bool(m.counter))
            if counter is not None and rng.random() < COUNTER_CHANCE * level.wits:
                return self._press(*counter, toward)
            if level.supers and self._super_counters(me) and rng.random() < 0.5:
                # A super that is a counter is an answer, not an opening: now is when.
                return InputFrame((0.0, 0.0), frozenset(), {"heart_heat": 1})
            if rng.random() < 0.35:
                presses["dash"] = 1
                side = Vec2(-toward.y, toward.x) * rng.choice((-1, 1))
                return InputFrame(quantize_8(side.x, side.y, 0.1), frozenset(), presses)
            self.guard_f = rng.randint(14, 30)
            return InputFrame((0.0, 0.0), frozenset({"guard"}), {})

        # Chains: press again while the blow lands.
        attack = me.attack
        if attack is not None and attack.connected and attack.move.chains:
            # A branching chain: any of its buttons goes on, each its own way.
            if rng.random() < level.combo:
                presses[rng.choice([button for button, _ in attack.move.chains])] = 1
            return InputFrame((0.0, 0.0), frozenset(), presses)
        if attack is not None and attack.connected and attack.move.chain:
            if rng.random() < level.combo:
                presses[attack.slot or "light"] = 1
            return InputFrame((0.0, 0.0), frozenset(), presses)
        if attack is not None and self._wants_out(me, distance):
            return InputFrame(press_counts={"guard": 1})
        if not me.can_act() and me.state != State.BREATHE:
            return InputFrame()

        trick = self._trick(me, seen, distance, toward, props)
        if trick is not None:
            return trick

        # Style: the Stand out, Hamon to breathe, blood to freeze.
        style = me.kit.style
        if self.breath_f:
            self.breath_f -= 1
            if distance > 90 and self.breath_f:
                return InputFrame((0.0, 0.0), frozenset({"stand"}), {})
            self.breath_f = 0
        if me.kit.breathes and me.hamon < 40 and distance > 120 and rng.random() < 0.05:
            self.breath_f = rng.randint(40, 90)
            return InputFrame((0.0, 0.0), frozenset({"stand"}), {"stand": 1})
        stance_on = me.style.params.get("on")
        toggles = style == "stance_toggle" and stance_on and me.stance != stance_on
        if toggles and rng.random() < 0.04:
            return InputFrame(press_counts={"stand": 1})
        if style == "stance_cycle" and rng.random() < 0.012:
            # Several movesets on one key: it calls the next one in now and then, so
            # the whole kit shows up in Arcade and against the computer.
            return InputFrame(press_counts={"stand": 1})
        if style == "vampire" and me.stance != stance_on and distance < FREEZE_RANGE:
            blood = me.rules.vampire_stance_min_blood * 2  # enough to strike with it
            if me.blood > blood and rng.random() < FREEZE_CHANCE:
                return InputFrame(press_counts={"stand": 1})
        if style == "move" and distance > 60 and me.buff is None:
            # The key is a move of its own: an outlet laid down, a gun spun.
            own = me.kit.move(me.stance, me.style.params.get("move", "style"))
            if (
                own is not None
                and me.cooldowns.get(own, 0) <= 0
                and rng.random() < STYLE_MOVE_CHANCE
            ):
                return InputFrame(press_counts={"stand": 1})

        # Supers: when the opponent is open and close (never a counter: nothing to catch).
        ready = level.supers and me.hh >= me.rules.hha_cost and not self._super_counters(me)
        ready = ready and not self._saves_up(me)
        if ready and distance < 70 and rng.random() < 0.04:
            direction = toward if me.hh >= me.rules.gha_cost else Vec2()
            return InputFrame(
                quantize_8(direction.x, direction.y, 0.1), frozenset(), {"heart_heat": 1}
            )

        # Punish: a move that missed, or someone posing or breathing.
        if (seen.recovering or seen.vulnerable) and rng.random() < level.punish:
            choice = self._best_slot(me, distance, ranged=distance > 60)
            if choice is not None:
                slot, variant = choice
                presses[slot] = 1
                if variant:
                    move = (toward.x, toward.y)
                return InputFrame(quantize_8(*move, 0.1), frozenset(), presses)

        # Footsies: walk to the range the kit likes, strafing a little; strike in range.
        far_moves = self._far_moves(me)
        likes = self._likes_range(far_moves)
        if rng.random() < 0.02:
            self.strafe = rng.choice((-0.6, 0.0, 0.0, 0.6))
        if distance > likes + 12:
            move = (toward.x - toward.y * self.strafe, toward.y + toward.x * self.strafe)
        elif distance < likes - 30 and likes > 60:
            move = (-toward.x, -toward.y)
        # A brawler pokes now and then on its way in; only a zoner fights from afar.
        poke = POKE[min(far_moves, len(POKE) - 1)] if distance > 60 else 1.0
        if rng.random() < level.aggression * poke:
            choice = self._best_slot(me, distance, ranged=distance > 60)
            if choice is not None:
                slot, variant = choice
                presses[slot] = 1
                move = (toward.x, toward.y) if variant else (0.0, 0.0)
        if distance > 150 and rng.random() < 0.003:
            return InputFrame((0.0, 0.0), frozenset({"pose"}), {})
        return InputFrame(quantize_8(*move, 0.1), frozenset(held), presses)

    # The tricks of a kit ---------------------------------------------------------------

    def _trick(
        self, me: Fighter, seen: Seen, distance: float, toward: Vec2, props: Sequence[Obstacle]
    ) -> InputFrame | None:
        """What this kit, or this arena, offers right now besides blows. None: nothing."""
        rng, wits = self.rng, self.level.wits
        if self.send_f:
            self.send_f -= 1
            return InputFrame((0.0, 0.0), frozenset({"stand"}), {})
        if seen.hidden and rng.random() < HIDDEN_DODGE * wits:
            side = Vec2(-toward.y, toward.x) * rng.choice((-1, 1))
            return InputFrame(quantize_8(side.x, side.y, 0.1), frozenset(), {"dash": 1})
        if me.carrying is not None:
            if distance < THROW_RANGE and rng.random() < THROW_CHANCE:
                return InputFrame(press_counts={"pose": 1})
            return None
        if me.can_awaken and self.awaken_wait == 0 and rng.random() < AWAKEN_CHANCE * wits:
            quick = me.kit.awakening.break_hitstun_f == 0  # a flash: nothing to be broken
            room = min(AWAKEN_ROOM * me.kit.awakening.charge_f, AWAKEN_ROOM_MAX)
            if quick or distance > room:
                return InputFrame(press_counts={"power_up": 1})
        if distance < STOP_RANGE and rng.random() < STOP_CHANCE * wits:
            stop = self._slot_for(me, lambda m: m.time_stop_f > 0)
            if stop is not None:
                return self._press(*stop, toward)
        if me.buff is None and distance > 50 and rng.random() < BUFF_CHANCE * wits:
            buff = self._slot_for(me, lambda m: m.buff is not None and move_reach(m) == 0)
            if buff is not None:
                return self._press(*buff, toward)
        far = distance > SEND_RANGE
        sends = me.style.params.get("remote") and not me.stance_locked
        if sends and far and rng.random() < SEND_CHANCE * wits:
            self.send_f = me.rules.remote_hold_f
            return InputFrame((0.0, 0.0), frozenset({"stand"}), {})
        return self._go_for_a_prop(me, distance, props)

    def _go_for_a_prop(
        self, me: Fighter, distance: float, props: Sequence[Obstacle]
    ) -> InputFrame | None:
        """With the opponent far off, walk to something near that can be thrown, and pick
        it up."""
        if self.fetch is None:
            if distance < SEND_RANGE or self.rng.random() >= FETCH_CHANCE * self.level.wits:
                return None
            near = [o for o in props if o.free and o.rect.distance_to(me.pos) < FETCH_RANGE]
            if not near:
                return None
            self.fetch = min(near, key=lambda o: o.rect.distance_to(me.pos))
            self.fetch_f = FETCH_F
        prop = self.fetch
        self.fetch_f -= 1
        if self.fetch_f <= 0 or not prop.free or distance < SEND_RANGE * 0.6:
            self.fetch = None
            return None
        if prop.rect.distance_to(me.pos) <= me.rules.throw_reach + me.rules.body_radius:
            self.fetch = None
            return InputFrame(press_counts={"pose": 1})
        way = (prop.rect.center - me.pos).normalized()
        return InputFrame(quantize_8(way.x, way.y, 0.1))

    def _in_stopped_time(self, me: Fighter, foe: Fighter) -> InputFrame:
        """They cannot move and it can: go to them and strike, over and over."""
        rng, level = self.rng, self.level
        offset = foe.pos - me.pos  # nothing to react to: they stand where they stood
        distance = offset.length()
        toward = offset.normalized() if distance > 0 else me.facing
        attack = me.attack
        if attack is not None and attack.connected and rng.random() < level.combo:
            buttons = [button for button, _ in attack.move.chains]
            button = rng.choice(buttons) if buttons else attack.slot or "light"
            return InputFrame(press_counts={button: 1})
        if not me.can_act():
            return InputFrame()
        if rng.random() < 0.25 + 0.5 * level.wits:
            choice = self._best_slot(me, distance, ranged=False)
            if choice is not None and (distance < 60 or rng.random() < 0.1):
                return self._press(*choice, toward)
        way = quantize_8(toward.x, toward.y, 0.1)
        dash = {"dash": 1} if distance > 90 and rng.random() < 0.1 * level.wits else {}
        return InputFrame(way if distance > 24 else (0.0, 0.0), frozenset(), dash)

    def _wants_out(self, me: Fighter, distance: float) -> bool:
        """Its blow missed or was guarded and leaves it open at arm's length: half a bar
        buys it back, when there is one to spare."""
        attack, rules = me.attack, me.rules
        phase, spent, length = attack.phase_info()
        if phase != 2 or spent != 1 or length < 16 or attack.connected or distance > 60:
            return False
        if me.hh < rules.hha_cost + rules.flash_cancel_cost or self._saves_up(me):
            return False
        return self.rng.random() < CANCEL_CHANCE * self.level.wits

    def _steer_stand(self, me: Fighter, seen: Seen, distance: float) -> InputFrame:
        """The Stand is away: bring it to them, strike from there, and call it back
        before they get to the body that stands defenceless."""
        rng = self.rng
        self.send_f = 0
        self.sent_f += 1
        if not me.can_act():
            return InputFrame()
        if (self.sent_f > SENT_F or distance < BODY_ALARM) and rng.random() < 0.2:
            return InputFrame(press_counts={"stand": 1})
        offset = seen.pos - me.strike_origin()
        gap = offset.length()
        toward = offset.normalized() if gap > 0 else me.facing
        if rng.random() < self.level.aggression:
            choice = self._best_slot(me, gap, ranged=False)
            if choice is not None:
                return self._press(*choice, toward)
        if gap < 20:
            return InputFrame()
        return InputFrame(quantize_8(toward.x, toward.y, 0.1))
