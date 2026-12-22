"""The body skeleton, its proportions, its poses, and the animation table.

Coordinates are pixels inside a square cell (64 px by default), feet near the bottom.
Views are "down" (facing the camera), "up" (back to the camera) and "right"
(profile); "left" is mirrored by the game. In profile, index 0 of a pair is the far
limb and 1 the near one.

Poses were authored for limbs of 9 px; hand and foot offsets are scaled by the real
arm and leg lengths, so every body shape can play the same animations.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, fields

Point = tuple[float, float]
DIRECTIONS = ("down", "up", "right")
LYING = ("lying0", "lying1")  # knocked-out frames, drawn by rotating a standing pose
POSE_LIMB = 9.0  # limb length the pose offsets were written for
MAX_REACH_SCALE = 1.45


@dataclass(frozen=True)
class Build:
    """Body proportions in pixels. The defaults are a standard adult, about 44 px tall."""

    head_r: float = 5.6
    neck: float = 1.5  # gap between the chin and the shoulder line
    torso: float = 13.0  # shoulder line to hips
    legs: float = 16.0  # hips to ankles
    arms: float = 14.0  # shoulder to hand, arms hanging
    shoulders: float = 8.0  # half the shoulder width
    hips: float = 3.2  # half the gap between the legs
    torso_r: float = 5.6
    arm_r: float = 2.0
    leg_r: float = 2.4
    hand_r: float = 2.1
    foot_r: float = 2.3


@dataclass(frozen=True)
class Pose:
    """Offsets from the neutral stance, in pixels. Hands and feet are relative to rest."""

    bob: float = 0.0  # whole upper body down
    lean: float = 0.0  # upper body forward (profile) or sideways (front/back)
    head: Point = (0.0, 0.0)
    hand_l: Point = (0.0, 0.0)  # screen-left hand, or far hand in profile
    hand_r: Point = (0.0, 0.0)  # screen-right hand, or near hand in profile
    foot_l: Point = (0.0, 0.0)
    foot_r: Point = (0.0, 0.0)
    big_hand_r: bool = False  # foreshortened fist coming at the viewer
    # Joints, for poses: where the elbow or the knee sits, from the middle of the limb
    # (scaled like the hands). Zero leaves the limb straight, as every move draws it.
    elbow_l: Point = (0.0, 0.0)
    elbow_r: Point = (0.0, 0.0)
    knee_l: Point = (0.0, 0.0)
    knee_r: Point = (0.0, 0.0)
    sway: float = 0.0  # the hips slide sideways (front/back) or forward (profile)


@dataclass(frozen=True)
class Limb:
    """An arm or a leg: from its root (shoulder, hip) through its joint (elbow, knee) to
    its end (hand, foot). A straight limb is drawn and measured exactly as the single
    segment root-end always was; a bent one is two segments."""

    root: Point
    joint: Point
    end: Point
    bent: bool

    def _lengths(self) -> tuple[float, float]:
        return math.dist(self.root, self.joint), math.dist(self.joint, self.end)

    def point(self, t: float) -> Point:
        """The point a fraction `t` of the way along the limb, from the root."""
        (ax, ay), (bx, by) = self.root, self.end
        if not self.bent:
            return ax + (bx - ax) * t, ay + (by - ay) * t
        first, second = self._lengths()
        share = first / ((first + second) or 1e-9)
        if t <= share:
            u = t / (share or 1e-9)
            (jx, jy) = self.joint
            return ax + (jx - ax) * u, ay + (jy - ay) * u
        u = (t - share) / ((1 - share) or 1e-9)
        (jx, jy) = self.joint
        return jx + (bx - jx) * u, jy + (by - jy) * u

    def path(self, t0: float = 0.0, t1: float = 1.0) -> list[Point]:
        """The corners of the part of the limb from `t0` to `t1`."""
        corners = [self.point(t0)]
        if self.bent:
            first, second = self._lengths()
            share = first / ((first + second) or 1e-9)
            if t0 < share < t1:
                corners.append(self.joint)
        corners.append(self.point(t1))
        return corners

    def pixels(self, r: float, t0: float = 0.0, t1: float = 1.0) -> set:
        """The limb (or the part of it from `t0` to `t1`) drawn `r` pixels thick."""
        from .raster import capsule

        corners = self.path(t0, t1)
        found: set = set()
        for a, b in zip(corners, corners[1:], strict=False):
            found |= capsule(*a, *b, r)
        return found

    def end_direction(self) -> Point:
        """Unit vector along the last segment, toward the end (the forearm, the shin)."""
        start = self.joint if self.bent else self.root
        dx, dy = self.end[0] - start[0], self.end[1] - start[1]
        norm = math.hypot(dx, dy) or 1e-9
        return dx / norm, dy / norm


@dataclass(frozen=True)
class Skeleton:
    view: str
    build: Build
    head: Point
    torso: tuple[Point, Point, float]  # capsule: top, bottom, radius
    shoulders: tuple[Point, Point]
    hands: tuple[Point, Point]
    hips: tuple[Point, Point]
    feet: tuple[Point, Point]
    shoulder_y: float
    hip_y: float
    lean: float
    big_hand: bool
    arms: tuple[Limb, Limb]  # same order as shoulders and hands
    legs: tuple[Limb, Limb]  # same order as hips and feet

    @property
    def head_r(self) -> float:
        return self.build.head_r

    @property
    def k(self) -> float:
        """Head scale: head-relative shapes were designed for a head radius of 7."""
        return self.build.head_r / 7.0

    @property
    def center_x(self) -> float:
        return (self.torso[0][0] + self.torso[1][0]) / 2

    def at(self, dx: float, dy: float) -> Point:
        """A point given relative to the head center, in head units."""
        return self.head[0] + dx * self.k, self.head[1] + dy * self.k


def feet_line(cell: int) -> float:
    return cell - 6.0


def make_skeleton(view: str, pose: Pose, build: Build, cell: int) -> Skeleton:
    cx = cell / 2
    feet_y = feet_line(cell)
    # Long arms swing a little less than their length, so punches stay inside the cell.
    arm_k = min(build.arms / POSE_LIMB, MAX_REACH_SCALE)
    leg_k = build.legs / POSE_LIMB
    b, lean = pose.bob, pose.lean
    hip_y = feet_y - build.legs + b * 0.5
    shoulder_y = feet_y - build.legs - build.torso + b
    head_y = shoulder_y - build.neck - build.head_r + pose.head[1]

    def inside(value: float, margin: float) -> float:
        return min(cell - margin, max(margin, value))

    def hand(x: float, y: float, off: Point) -> Point:
        # Hands raised high or thrown far (poses, punches) stay inside the cell, outline
        # included; gloves and cuffs stick out a little.
        margin = build.hand_r + 4
        return inside(x + off[0] * arm_k, margin), inside(y + off[1] * arm_k, margin)

    def foot(x: float, off: Point) -> Point:
        # Kicks and sweeps reach far, but the boot stays inside the cell.
        margin = build.foot_r + 8  # pointed boots reach past the foot
        return inside(x + off[0] * leg_k, margin), feet_y + off[1] * leg_k

    def joint(root: Point, end: Point, off: Point, k: float) -> tuple[Point, bool]:
        # The elbow or knee: the middle of the limb, moved by the pose (scaled like the
        # hand or foot), kept inside the cell. No offset: a straight limb.
        if off == (0.0, 0.0):
            return ((root[0] + end[0]) / 2, (root[1] + end[1]) / 2), False
        margin = build.hand_r + 3
        mx, my = (root[0] + end[0]) / 2 + off[0] * k, (root[1] + end[1]) / 2 + off[1] * k
        return (inside(mx, margin), inside(my, margin)), True

    def limbs(roots, ends, offs, k) -> tuple[Limb, Limb]:
        made = []
        for root, end, off in zip(roots, ends, offs, strict=True):
            point, bent = joint(root, end, off, k)
            made.append(Limb(root, point, end, bent))
        return made[0], made[1]

    sway = pose.sway
    if view == "right":
        torso_r = build.torso_r * 0.87
        shoulder = (cx + lean, shoulder_y + 1)
        shoulders = (shoulder, (shoulder[0] + 1.5, shoulder[1]))
        hands = (
            hand(shoulder[0] - 1, shoulder_y + build.arms, pose.hand_l),
            hand(shoulder[0] + 2.5, shoulder_y + build.arms, pose.hand_r),
        )
        hips = ((cx - 1 + sway, hip_y), (cx + 1 + sway, hip_y))
        feet = (foot(cx - 2, pose.foot_l), foot(cx + 2, pose.foot_r))
        return Skeleton(
            view=view,
            build=build,
            head=(cx + 1 + lean * 1.2 + pose.head[0], head_y),
            torso=((cx + lean, shoulder_y + torso_r - 3.2), (cx + sway, hip_y - 2), torso_r),
            shoulders=shoulders,
            hands=hands,
            hips=hips,
            feet=feet,
            shoulder_y=shoulder_y,
            hip_y=hip_y,
            lean=lean,
            big_hand=False,
            arms=limbs(shoulders, hands, (pose.elbow_l, pose.elbow_r), arm_k),
            legs=limbs(hips, feet, (pose.knee_l, pose.knee_r), leg_k),
        )
    half = build.shoulders
    shoulders = ((cx - half + lean, shoulder_y), (cx + half + lean, shoulder_y))
    hands = (
        hand(cx - half - 2 + lean, shoulder_y + build.arms, pose.hand_l),
        hand(cx + half + 2 + lean, shoulder_y + build.arms, pose.hand_r),
    )
    hips = ((cx - build.hips + sway, hip_y), (cx + build.hips + sway, hip_y))
    feet = (foot(cx - build.hips, pose.foot_l), foot(cx + build.hips, pose.foot_r))
    return Skeleton(
        view=view,
        build=build,
        head=(cx + lean + pose.head[0], head_y),
        torso=(
            (cx + lean, shoulder_y + build.torso_r - 3.2),
            (cx + lean * 0.5 + sway, hip_y - 2),
            build.torso_r,
        ),
        shoulders=shoulders,
        hands=hands,
        hips=hips,
        feet=feet,
        shoulder_y=shoulder_y,
        hip_y=hip_y,
        lean=lean,
        big_hand=pose.big_hand_r,
        arms=limbs(shoulders, hands, (pose.elbow_l, pose.elbow_r), arm_k),
        legs=limbs(hips, feet, (pose.knee_l, pose.knee_r), leg_k),
    )


# Animations: name -> (fps, loop, phases, frames). A frame is a Pose or a LYING marker.

AnimTable = dict[str, tuple[int, bool, list[int] | None, list]]


def animations(view: str, pose_name: str = "raise") -> AnimTable:
    side = view == "right"
    up = view == "up"
    fwd = -1 if up else 1  # "toward the target" on the screen's y axis, front/back views

    def punch(reach: float) -> Pose:
        if side:
            return Pose(
                lean=1.5, hand_r=(reach, -8), hand_l=(-3, -2), foot_r=(3, 0), foot_l=(-2, 0)
            )
        return Pose(hand_r=(-6, (-14 if up else -3) * (reach / 12)), big_hand_r=not up)

    idle = [Pose(bob=b, hand_l=(0, b * 0.5), hand_r=(0, b * 0.5)) for b in (0, 0, 1, 1)]
    if side:
        walk = [
            Pose(bob=0, foot_l=(-4, 0), foot_r=(4, 0), hand_l=(3, -1), hand_r=(-3, -1)),
            Pose(bob=-1, foot_l=(0, -1), foot_r=(0, 0)),
            Pose(bob=0, foot_l=(4, 0), foot_r=(-4, 0), hand_l=(-3, -1), hand_r=(3, -1)),
            Pose(bob=-1, foot_l=(0, 0), foot_r=(0, -1)),
        ]
    else:
        walk = [
            Pose(bob=0, foot_l=(0, -2), hand_l=(0, 2 * fwd), hand_r=(0, -2 * fwd)),
            Pose(bob=-1),
            Pose(bob=0, foot_r=(0, -2), hand_l=(0, -2 * fwd), hand_r=(0, 2 * fwd)),
            Pose(bob=-1),
        ]
    if side:
        # A jab: the fist chambered at the chest (elbow back), the guard hand up, a step
        # in as the arm snaps out, the other shoulder pulled back, then back to guard.
        light = [
            Pose(lean=-1, hand_r=(1, -9), elbow_r=(-3, 1), hand_l=(4, -10), foot_l=(-2, 0)),
            Pose(lean=0.5, hand_r=(7, -10), hand_l=(2, -10), foot_r=(2, 0), foot_l=(-2, 0)),
            Pose(lean=2, hand_r=(13, -10), hand_l=(-1, -9), foot_r=(4, 0), foot_l=(-3, 0)),
            Pose(lean=1.5, hand_r=(12, -9), hand_l=(0, -9), foot_r=(4, 0), foot_l=(-3, 0)),
            Pose(lean=0.5, hand_r=(4, -9), elbow_r=(-2, 2), hand_l=(3, -10), foot_r=(2, 0)),
            Pose(hand_r=(2, -7), elbow_r=(-1, 1), hand_l=(3, -8)),
        ]
    else:
        light = [
            Pose(lean=-1, hand_r=(-2, -7 if up else -5), hand_l=(3, -8)),
            Pose(hand_r=(-4, -10 if up else -4), hand_l=(3, -8)),
            punch(12),
            punch(10),
            Pose(lean=0.5, hand_r=(-2, -6 if up else -3), hand_l=(3, -7)),
            Pose(hand_r=(-1, -4 if up else -2), hand_l=(2, -5)),
        ]
    if side:
        # A straight thrown from the hip: the body coils back and down, the fist cocked
        # behind (elbow up), the guard hand out front; then the lunge, the fist all the
        # way out and the other hand snapped back to the hip; a long settle.
        heavy = [
            Pose(lean=-2, bob=1, hand_r=(-5, -7), elbow_r=(-1, -3), hand_l=(5, -10)),
            Pose(
                lean=-3,
                bob=2,
                head=(-1, 0),
                hand_r=(-8, -8),
                elbow_r=(-2, -3),
                hand_l=(6, -11),
                foot_l=(-3, 0),
                knee_r=(1, 1),
            ),
            Pose(
                lean=3.5,
                bob=-1,
                hand_r=(15, -10),
                hand_l=(-5, -4),
                elbow_l=(-2, 1),
                foot_r=(6, 0),
                foot_l=(-5, 0),
            ),
            Pose(
                lean=3,
                hand_r=(14, -9),
                hand_l=(-4, -4),
                elbow_l=(-2, 1),
                foot_r=(6, 0),
                foot_l=(-5, 0),
            ),
            Pose(lean=1.5, hand_r=(6, -8), elbow_r=(-2, 2), hand_l=(1, -6), foot_r=(4, 0)),
            Pose(lean=0.5, hand_r=(2, -6), elbow_r=(-1, 1), hand_l=(3, -8), foot_r=(1, 0)),
        ]
        special = [
            Pose(lean=-1, hand_r=(-4, -4), hand_l=(-5, -4)),
            Pose(lean=-1.5, bob=1, hand_r=(-5, -5), hand_l=(-6, -5)),
            Pose(lean=2, hand_r=(11, -9), hand_l=(10, -7), foot_r=(3, 0)),
            Pose(lean=1, hand_r=(8, -8), hand_l=(7, -6)),
        ]
        dash = [
            Pose(lean=3, bob=1, hand_l=(-6, -3), hand_r=(-5, -4), foot_l=(-5, 0), foot_r=(5, -1)),
            Pose(lean=3.5, bob=1, hand_l=(-7, -4), hand_r=(-6, -5), foot_l=(-6, 0), foot_r=(6, 0)),
        ]
        guard = [Pose(lean=-0.5, bob=1, hand_r=(5, -14), hand_l=(4, -11), foot_l=(-2, 0))]
        # Carrying something heavy: both hands up over the head, knees a little bent.
        carry = [
            Pose(lean=-0.5, bob=1, hand_r=(2, -21), hand_l=(0, -20), foot_l=(-1, 0)),
            Pose(lean=-0.5, bob=2, hand_r=(2, -20), hand_l=(0, -19), foot_l=(-1, 0)),
        ]
        hurt = [
            Pose(lean=-3, head=(-2, 0), hand_r=(-4, -8), hand_l=(-6, -6), foot_r=(2, 0)),
            Pose(lean=-2, head=(-1, 1), bob=1, hand_r=(-3, -5), hand_l=(-5, -4)),
        ]
    else:
        # Facing or back to us: the fist drawn back past the hip and the body turned,
        # then driven out (at us, foreshortened; away, high), the other hand to the hip.
        heavy = [
            Pose(bob=1, lean=-1, hand_r=(2, -3), hand_l=(3, -9)),
            Pose(bob=2, lean=-1.5, hand_r=(3, -2), hand_l=(4, -10), foot_l=(-1, 0)),
            Pose(
                bob=-1,
                lean=1.5,
                hand_r=(-6, -17 if up else -4),
                hand_l=(4, -2),
                big_hand_r=not up,
                foot_r=(1, 0),
            ),
            Pose(
                bob=-1,
                lean=1,
                hand_r=(-6, -16 if up else -4),
                hand_l=(4, -2),
                big_hand_r=not up,
                foot_r=(1, 0),
            ),
            Pose(lean=0.5, hand_r=(-3, -8 if up else -3), hand_l=(2, -4)),
            Pose(hand_r=(-1, -4 if up else -2), hand_l=(2, -4)),
        ]
        special = [
            Pose(bob=1, hand_r=(-3, -6), hand_l=(3, -6)),
            Pose(bob=1, hand_r=(-4, -8), hand_l=(4, -8)),
            Pose(hand_r=(-8, -16 if up else -5), hand_l=(8, -16 if up else -5), big_hand_r=not up),
            Pose(hand_r=(-7, -14 if up else -4), hand_l=(7, -14 if up else -4)),
        ]
        dash = [
            Pose(bob=2, hand_l=(-3, -2 * fwd), hand_r=(3, -2 * fwd), foot_l=(-2, 0), foot_r=(2, 0)),
            Pose(
                bob=2, hand_l=(-4, -3 * fwd), hand_r=(4, -3 * fwd), foot_l=(-2, -1), foot_r=(2, -1)
            ),
        ]
        guard = [Pose(bob=1, hand_r=(-8, -9), hand_l=(8, -9))]
        carry = [
            Pose(bob=1, hand_r=(-5, -21), hand_l=(5, -21)),
            Pose(bob=2, hand_r=(-5, -20), hand_l=(5, -20)),
        ]
        hurt = [
            Pose(lean=2, head=(1, -1), hand_r=(4, -10), hand_l=(-4, -10), foot_l=(-1, 0)),
            Pose(lean=1, head=(1, 0), bob=1, hand_r=(3, -6), hand_l=(-3, -6)),
        ]
    ko = [hurt[0], Pose(bob=5, lean=-2, head=(-1, 2), hand_l=(-3, 2), hand_r=(3, 2)), *LYING]
    return {
        "idle": (6, True, None, idle),
        "walk": (10, True, None, walk),
        "light": (12, False, [2, 2, 2], light),
        "heavy": (12, False, [2, 2, 2], heavy),
        "special": (12, False, [2, 1, 1], special),
        "dash": (14, False, None, dash),
        "guard": (1, True, None, guard),
        "carry": (4, True, None, carry),
        "hurt": (10, False, None, hurt),
        "ko": (8, False, None, ko),
        "pose": (3, True, None, pose_frames(pose_name, view)),
        **combat_moves(view),
    }


def combat_moves(view: str) -> AnimTable:
    """Moves beyond punches: kicks, headbutt, sweep, leap, counter stance, grab..."""
    side, up = view == "right", view == "up"
    fwd = -1 if up else 1
    if side:
        # The knee comes up first (chambered), then the leg snaps out straight, the body
        # leaning away and the arms out for balance; the knee folds back before landing.
        kick = [
            Pose(lean=-1, foot_r=(2, -7), knee_r=(3, -2), hand_r=(1, -9), hand_l=(3, -10)),
            Pose(
                lean=-2, bob=-1, foot_r=(4, -10), knee_r=(4, -3), hand_r=(-2, -9), hand_l=(2, -10)
            ),
            Pose(lean=-3, foot_r=(12, -9), hand_r=(-5, -8), hand_l=(-3, -11)),
            Pose(lean=-3, foot_r=(11, -9), hand_r=(-5, -8), hand_l=(-3, -11)),
            Pose(lean=-1.5, foot_r=(4, -6), knee_r=(3, -2), hand_r=(-1, -8), hand_l=(2, -9)),
            Pose(lean=-0.5, foot_r=(2, -1), hand_r=(1, -6), hand_l=(2, -7)),
        ]
        kick_high = [
            Pose(lean=-1.5, foot_r=(2, -8), hand_r=(-2, -9), hand_l=(-4, -6)),
            Pose(lean=-3.5, head=(-1, 0), foot_r=(10, -15), hand_r=(-5, -9), hand_l=(-6, -6)),
            Pose(lean=-3.5, head=(-1, 0), foot_r=(9, -14), hand_r=(-5, -9), hand_l=(-6, -6)),
            Pose(lean=-1, foot_r=(3, -3)),
        ]
        headbutt = [
            Pose(lean=-2.5, head=(-2, 0), hand_r=(-3, -3), hand_l=(-4, -3)),
            Pose(lean=-3, head=(-2, -1), hand_r=(-4, -4), hand_l=(-5, -4)),
            Pose(lean=4.5, head=(4, 2), hand_r=(-4, -2), hand_l=(-5, -2), foot_r=(4, 0)),
            Pose(lean=4, head=(3, 2), hand_r=(-3, -2), hand_l=(-4, -2), foot_r=(4, 0)),
            Pose(lean=1, head=(1, 0)),
        ]
        sweep = [
            Pose(bob=4, lean=1, hand_r=(3, 2), hand_l=(-2, 3), foot_r=(3, 0)),
            Pose(bob=5, lean=2, hand_r=(4, 4), hand_l=(-3, 5), foot_r=(12, 0), foot_l=(-2, 0)),
            Pose(bob=5, lean=-1, hand_r=(-2, 4), hand_l=(3, 5), foot_r=(-11, 0), foot_l=(2, 0)),
            Pose(bob=2, foot_r=(1, 0)),
        ]
        leap = [
            Pose(bob=3, lean=1, hand_r=(-3, -3), hand_l=(-4, -2)),
            Pose(lean=-1, hand_r=(3, -15), hand_l=(1, -13), foot_r=(3, -8), foot_l=(-1, -6)),
            Pose(lean=3, hand_r=(-4, -10), hand_l=(-5, -9), foot_r=(10, -4), foot_l=(-4, -7)),
            Pose(bob=3, lean=1, hand_r=(2, -4), hand_l=(-2, -3), foot_r=(3, 0), foot_l=(-3, 0)),
        ]
        counter = [
            Pose(lean=-1, bob=1, hand_r=(6, -11), hand_l=(5, -9), foot_l=(-3, 0)),
            Pose(lean=-1.5, bob=1, hand_r=(5, -12), hand_l=(6, -10), foot_l=(-3, 0)),
            Pose(lean=0.5, hand_r=(3, -6), hand_l=(2, -5)),
        ]
        grab = [
            Pose(lean=1, hand_r=(4, -8), hand_l=(3, -7)),
            Pose(lean=3, hand_r=(11, -9), hand_l=(10, -8), foot_r=(4, 0)),
            Pose(lean=1, hand_r=(5, -10), hand_l=(4, -9), foot_r=(2, 0)),
        ]
        uppercut = [
            Pose(bob=3, lean=1, hand_r=(1, -1), hand_l=(-2, -4)),
            Pose(lean=1.5, hand_r=(6, -22), hand_l=(-3, -5), foot_r=(3, 0)),
            Pose(lean=1.5, hand_r=(5, -21), hand_l=(-3, -5), foot_r=(3, 0)),
            Pose(lean=0.5, hand_r=(3, -8)),
        ]
        tackle = [
            Pose(lean=2.5, bob=1, hand_r=(1, -7), hand_l=(-1, -6), foot_l=(-4, 0)),
            Pose(lean=4.5, bob=2, hand_r=(2, -7), hand_l=(0, -6), foot_r=(5, 0), foot_l=(-5, 0)),
        ]
    else:
        kick = [
            Pose(foot_r=(1, -5), hand_r=(-3, -7), hand_l=(3, -7)),
            Pose(bob=-1, foot_r=(1, -8), hand_r=(-4, -8), hand_l=(4, -8)),
            Pose(bob=-1, lean=-1, foot_r=(2, -11), hand_r=(-5, -6), hand_l=(5, -7)),
            Pose(bob=-1, lean=-1, foot_r=(2, -10), hand_r=(-5, -6), hand_l=(5, -7)),
            Pose(foot_r=(1, -5), hand_r=(-3, -6), hand_l=(3, -6)),
            Pose(foot_r=(1, -2), hand_r=(-1, -4), hand_l=(1, -4)),
        ]
        kick_high = [
            Pose(lean=-1, foot_r=(2, -7), hand_r=(-3, -7)),
            Pose(lean=-2, foot_r=(5, -13), hand_r=(-4, -8), hand_l=(4, -6)),
            Pose(lean=-2, foot_r=(5, -12), hand_r=(-4, -8), hand_l=(4, -6)),
            Pose(foot_r=(1, -3)),
        ]
        headbutt = [
            Pose(head=(0, -2), bob=-1, hand_r=(-2, -3), hand_l=(2, -3)),
            Pose(head=(0, -3), bob=-1, hand_r=(-2, -4), hand_l=(2, -4)),
            Pose(head=(0, 3 * fwd), bob=2, hand_r=(-3, -2), hand_l=(3, -2)),
            Pose(head=(0, 2 * fwd), bob=2, hand_r=(-3, -2), hand_l=(3, -2)),
            Pose(bob=1),
        ]
        sweep = [
            Pose(bob=4, hand_r=(-2, 2), hand_l=(2, 2)),
            Pose(bob=5, lean=2, foot_r=(9, 0), hand_r=(-3, 3), hand_l=(3, 4)),
            Pose(bob=5, lean=-2, foot_l=(-9, 0), hand_r=(-3, 4), hand_l=(3, 3)),
            Pose(bob=2),
        ]
        leap = [
            Pose(bob=3, hand_r=(-2, -2), hand_l=(2, -2)),
            Pose(hand_r=(-3, -15), hand_l=(3, -15), foot_l=(-1, -6), foot_r=(1, -6)),
            Pose(bob=-1, hand_r=(-4, -9), hand_l=(4, -9), foot_r=(2, -8), foot_l=(-2, -5)),
            Pose(bob=3, hand_r=(-2, -3), hand_l=(2, -3)),
        ]
        counter = [
            Pose(bob=1, hand_r=(-9, -11), hand_l=(9, -11)),
            Pose(bob=1, hand_r=(-8, -12), hand_l=(8, -12)),
            Pose(hand_r=(-3, -5), hand_l=(3, -5)),
        ]
        grab = [
            Pose(hand_r=(-3, -6 * fwd), hand_l=(3, -6 * fwd)),
            Pose(bob=1, hand_r=(-5, -9), hand_l=(5, -9), big_hand_r=not up),
            Pose(hand_r=(-4, -8), hand_l=(4, -8)),
        ]
        uppercut = [
            Pose(bob=3, hand_r=(-1, -1), hand_l=(2, -4)),
            Pose(bob=-1, hand_r=(-4, -22), hand_l=(3, -5)),
            Pose(bob=-1, hand_r=(-4, -21), hand_l=(3, -5)),
            Pose(hand_r=(-2, -8)),
        ]
        tackle = [
            Pose(bob=2, hand_r=(-2, -6), hand_l=(2, -6)),
            Pose(bob=3, hand_r=(-1, -5), hand_l=(1, -5)),
        ]
    shoot, shoot_rapid, whip = gun_moves(view)
    cross, hook = chain_punches(view)
    return {
        "cross": (12, False, [2, 2, 2], cross),
        "hook": (12, False, [2, 2, 2], hook),
        "shoot": (12, False, [1, 1, 3], shoot),
        "shoot_rapid": (12, False, [1, 10, 2], shoot_rapid),
        "whip": (12, False, [1, 2, 2], whip),
        "kick": (12, False, [2, 2, 2], kick),
        "kick_high": (12, False, [1, 1, 2], kick_high),
        "headbutt": (12, False, [2, 1, 2], headbutt),
        "sweep": (12, False, [1, 2, 1], sweep),
        "leap": (12, False, [2, 1, 1], leap),
        "counter": (8, False, [1, 1, 1], counter),
        "grab": (12, False, [1, 1, 1], grab),
        "uppercut": (12, False, [1, 1, 2], uppercut),
        "tackle": (10, True, None, tackle),
    }


def chain_punches(view: str) -> tuple[list[Pose], list[Pose]]:
    """The blows that follow a jab in a chain: the cross (the other fist, the hips
    turning into it) and the hook (a wide swing round from the side, the body following
    it through)."""
    side, up = view == "right", view == "up"
    if side:
        cross = [
            Pose(lean=-0.5, sway=-1, hand_r=(3, -9), hand_l=(2, -10), elbow_l=(-2, 2)),
            Pose(lean=1.5, sway=1, hand_l=(9, -11), hand_r=(1, -8), foot_r=(3, 0), foot_l=(-3, 0)),
            Pose(
                lean=2.5, sway=2, hand_l=(14, -10), hand_r=(-1, -8), foot_r=(4, 0), foot_l=(-3, 0)
            ),
            Pose(
                lean=2, sway=1.5, hand_l=(13, -10), hand_r=(-1, -8), foot_r=(4, 0), foot_l=(-3, 0)
            ),
            Pose(lean=1, sway=0.5, hand_l=(5, -9), elbow_l=(-1, 2), hand_r=(2, -8), foot_r=(2, 0)),
            Pose(hand_l=(3, -9), hand_r=(2, -7)),
        ]
        hook = [
            Pose(lean=-1, hand_r=(-3, -10), elbow_r=(-2, -2), hand_l=(4, -10)),
            Pose(lean=0.5, hand_r=(5, -14), elbow_r=(0, -4), hand_l=(3, -9), foot_r=(1, 0)),
            Pose(
                lean=2.5,
                hand_r=(12, -11),
                elbow_r=(1, -3),
                hand_l=(0, -8),
                foot_r=(3, 0),
                foot_l=(-3, 0),
            ),
            Pose(lean=3, hand_r=(10, -8), hand_l=(-1, -7), foot_r=(3, 0), foot_l=(-3, 0)),
            Pose(lean=1, hand_r=(4, -7), elbow_r=(-1, 1), hand_l=(2, -8), foot_r=(1, 0)),
            Pose(hand_r=(2, -6), hand_l=(3, -8)),
        ]
    else:
        reach = -17 if up else -5
        cross = [
            Pose(lean=-1, hand_r=(-3, -8), hand_l=(1, -6)),
            Pose(lean=1, hand_r=(-2, -7), hand_l=(4, reach * 0.6)),
            Pose(lean=1.5, bob=-1, hand_r=(-1, -6), hand_l=(6, reach)),
            Pose(lean=1.5, bob=-1, hand_r=(-1, -6), hand_l=(6, reach + 1)),
            Pose(lean=0.5, hand_r=(-2, -6), hand_l=(3, -6)),
            Pose(hand_r=(-1, -4), hand_l=(2, -5)),
        ]
        hook = [
            Pose(lean=-1, hand_r=(4, -10), hand_l=(3, -8)),
            Pose(lean=0.5, hand_r=(1, -13 if up else -11), hand_l=(3, -7)),
            Pose(lean=2, hand_r=(-7, -15 if up else -9), hand_l=(2, -6)),
            Pose(lean=2.5, hand_r=(-9, -12 if up else -7), hand_l=(2, -6)),
            Pose(lean=1, hand_r=(-3, -6), hand_l=(2, -6)),
            Pose(hand_r=(-1, -4), hand_l=(2, -5)),
        ]
    return cross, hook


def gun_moves(view: str) -> tuple[list[Pose], list[Pose], list[Pose]]:
    """A gun in the near hand (a `pistol` part points along the forearm): a shot aimed
    at shoulder height and its recoil, a rapid volley, and a blow with the gun butt."""
    side, up = view == "right", view == "up"
    if side:
        draw = Pose(lean=-0.5, hand_r=(4, -7), elbow_r=(-2, 2), hand_l=(0, -2))
        aim = Pose(hand_r=(10, -10.5), hand_l=(-1, -2), foot_r=(2, 0), foot_l=(-2, 0))
        kick = Pose(
            lean=-1, head=(-1, 0), hand_r=(8, -14.5), hand_l=(-1, -2), foot_r=(2, 0), foot_l=(-2, 0)
        )
        settle = Pose(lean=-0.5, hand_r=(10, -11), hand_l=(-1, -2), foot_r=(1, 0))
        lower = Pose(hand_r=(6, -8), elbow_r=(-1, 2), hand_l=(0, -2))
        whip = [
            Pose(lean=-1.5, hand_r=(1, -21), elbow_r=(-2, -1), hand_l=(3, -9), foot_l=(-2, 0)),
            Pose(lean=1.5, hand_r=(12, -14), hand_l=(0, -6), foot_r=(3, 0), foot_l=(-2, 0)),
            Pose(lean=2.5, bob=1, hand_r=(11, -5), hand_l=(-2, -5), foot_r=(4, 0), foot_l=(-3, 0)),
            Pose(lean=2.5, bob=1, hand_r=(10, -4), hand_l=(-2, -5), foot_r=(4, 0), foot_l=(-3, 0)),
            Pose(lean=0.5, hand_r=(4, -6), elbow_r=(-1, 2), hand_l=(1, -6)),
        ]
    else:
        draw = Pose(hand_r=(-1, -6 if up else -4), hand_l=(1, -1))
        aim = Pose(hand_r=(-3, -16 if up else -8), hand_l=(1, -1))
        kick = Pose(lean=-0.5, head=(0, -1), hand_r=(-3, -19 if up else -12), hand_l=(1, -1))
        settle = Pose(hand_r=(-3, -16 if up else -9), hand_l=(1, -1))
        lower = Pose(hand_r=(-2, -8 if up else -5), hand_l=(1, -1))
        whip = [
            Pose(hand_r=(-2, -22), hand_l=(3, -8)),
            Pose(lean=1, hand_r=(-4, -17 if up else -12), hand_l=(2, -6)),
            Pose(lean=1.5, bob=1, hand_r=(-4, -13 if up else -5), hand_l=(2, -5)),
            Pose(lean=1.5, bob=1, hand_r=(-4, -12 if up else -4), hand_l=(2, -5)),
            Pose(hand_r=(-2, -6 if up else -3), hand_l=(2, -5)),
        ]
    shoot = [draw, aim, kick, settle, lower]
    shoot_rapid = [draw, *[aim, kick] * 5, settle, lower]
    return shoot, shoot_rapid, whip


# Signature poses: the JoJo pose of each character, picked by name in its look file
# (`pose = "point"`). Each gives two frames per view; the second breathes a little.


def _breathe(pose: Pose) -> list[Pose]:
    return [pose, Pose(**{**pose.__dict__, "bob": pose.bob + 1})]


def pose_frames(name: str, view: str) -> list[Pose]:
    side, up = view == "right", view == "up"
    if name == "point":
        # Points straight at the opponent, the other hand at the cap's brim.
        if side:
            frame = Pose(lean=-1, hand_r=(12, -10), hand_l=(1, -20), foot_r=(3, 0), foot_l=(-3, 0))
        elif up:
            frame = Pose(hand_r=(-3, -16), hand_l=(3, -20))
        else:
            frame = Pose(hand_r=(-6, -9), hand_l=(2, -20), big_hand_r=True, foot_l=(-1, 0))
    elif name == "arch":
        # Arched far back, one arm raised high, the other hand at the face.
        if side:
            frame = Pose(
                lean=-3.5,
                head=(-2, -1),
                hand_r=(2, -25),
                hand_l=(4, -15),
                foot_r=(5, 0),
                foot_l=(-4, 0),
            )
        elif up:
            frame = Pose(lean=-2.5, hand_l=(3, -26), hand_r=(-3, -16), foot_l=(-2, 0))
        else:
            frame = Pose(
                lean=2.5,
                head=(2, -1),
                hand_r=(-3, -27),
                hand_l=(3, -17),
                foot_l=(-3, 0),
                foot_r=(3, 0),
            )
    elif name == "frame_face":
        # Both hands raised before the face, fingers spread, the body twisted.
        if side:
            frame = Pose(
                lean=-1,
                head=(-1, 0),
                hand_r=(6, -17),
                hand_l=(8, -14),
                foot_l=(3, 0),
                foot_r=(-2, 0),
            )
        elif up:
            frame = Pose(hand_r=(-5, -16), hand_l=(5, -16))
        else:
            frame = Pose(
                lean=1.5,
                head=(1, 0),
                hand_r=(-6, -15),
                hand_l=(8, -17),
                foot_l=(2, 0),
                foot_r=(1, 0),
            )
    elif name == "point_up":
        # The index finger pointing to the sky, the other fist on the hip.
        if side:
            frame = Pose(lean=-0.5, hand_r=(3, -29), hand_l=(-3, -6), foot_r=(3, 0), foot_l=(-2, 0))
        elif up:
            frame = Pose(hand_l=(1, -29), hand_r=(-3, -6))
        else:
            frame = Pose(lean=1, hand_r=(-1, -29), hand_l=(4, -6), foot_l=(-2, 0))
    elif name == "spread":
        # Arms thrown wide and high: a Stand showing itself off.
        if side:
            frame = Pose(lean=-1.5, head=(-1, -1), hand_r=(7, -17), hand_l=(-7, -15))
        else:
            frame = Pose(hand_r=(9, -17), hand_l=(-9, -17), head=(0, -1))
    elif name == "flex":
        # Fists up, ready: a guard that dares the opponent.
        if side:
            frame = Pose(lean=1, hand_r=(9, -16), hand_l=(6, -13), foot_r=(4, 0), foot_l=(-3, 0))
        else:
            frame = Pose(hand_r=(-7, -15), hand_l=(7, -15), bob=1)
    else:  # "raise": the default, one arm up
        if side:
            frame = Pose(
                lean=-1.5,
                head=(-1, -1),
                hand_r=(4, -19),
                hand_l=(-4, -4),
                foot_r=(4, 0),
                foot_l=(-3, 0),
            )
        else:
            frame = Pose(lean=1, head=(1, -1), hand_r=(-11, -19), hand_l=(3, -2), foot_l=(-2, 0))
    return _breathe(frame)


POSE_NAMES = ("raise", "point", "arch", "frame_face", "point_up", "spread", "flex")


# Key poses: animations written in a look file instead of the code above. In-between
# frames are blended from two keys, so a move can last longer and still read smoothly.

POSE_FIELDS = tuple(f.name for f in fields(Pose))
POINT_FIELDS = (
    "head",
    "hand_l",
    "hand_r",
    "foot_l",
    "foot_r",
    "elbow_l",
    "elbow_r",
    "knee_l",
    "knee_r",
)


def blend(a: Pose, b: Pose, t: float) -> Pose:
    """The pose a fraction `t` of the way from `a` to `b`."""

    def mix(x: float, y: float) -> float:
        return x + (y - x) * t

    values = {}
    for name in POSE_FIELDS:
        x, y = getattr(a, name), getattr(b, name)
        if name in POINT_FIELDS:
            values[name] = (mix(x[0], y[0]), mix(x[1], y[1]))
        elif isinstance(x, bool):
            values[name] = x if t < 0.5 else y
        else:
            values[name] = mix(x, y)
    return Pose(**values)


@dataclass(frozen=True)
class KeyAnim:
    """An animation given as key poses, the same number for each of the three views."""

    views: dict[str, tuple[Pose, ...]]
    fps: int = 12
    loop: bool = False
    phases: tuple[int, ...] | None = None  # keys in the startup / active / recovery phases
    tween: int = 0  # in-between frames drawn after each key, toward the next one

    @property
    def keys(self) -> int:
        return len(self.views["down"])

    def _after(self, index: int) -> int:
        """In-betweens following key `index` (none after the last key unless it loops)."""
        last = index == self.keys - 1
        return 0 if self.keys < 2 or (last and not self.loop) else self.tween

    def frames(self, view: str) -> list[Pose]:
        keys = self.views[view]
        out: list[Pose] = []
        for i, key in enumerate(keys):
            out.append(key)
            following = keys[(i + 1) % len(keys)]
            steps = self._after(i)
            out += [blend(key, following, s / (steps + 1)) for s in range(1, steps + 1)]
        return out

    def frame_phases(self) -> list[int] | None:
        """The phases counted in drawn frames: in-betweens belong to the key before them."""
        if not self.phases:
            return None
        counts, index = [], 0
        for keys in self.phases:
            counts.append(sum(1 + self._after(i) for i in range(index, index + keys)))
            index += keys
        return counts
