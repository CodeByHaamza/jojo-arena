"""Bodies that are not human: a dog, a bird, a sand creature on wheels.

They read the very same poses as a human body (see skeleton.Pose), so every generated
animation and every key-pose animation works for them unchanged:

- `bob` and `lean` move the whole body (down, forward);
- `head` moves the head;
- the hands are the front paws (a dog) or the wing tips (a bird);
- the feet are the hind paws, the wheels or the talons.

A look says which body it has with `body_plan = "dog" | "bird"` and, in `[beast]`, which
of its palette colours go where (`muzzle`, `ears`, `inner_ear`, `beak`, `hood`...). The
`[body]` slots keep their usual meaning for the main masses: `torso` the body, `head`,
`arms` the front legs or the wings, `hands` the front paws, `legs` the hind legs, `feet`
the hind paws or the talons.
"""

from __future__ import annotations

from .raster import OUTLINE, Part, Point, capsule, disc, points, polygon
from .skeleton import Pose, feet_line

PLANS = ("human", "dog", "bird")


def _scaled(point: Point, k: float) -> Point:
    return point[0] * k, point[1] * k


def _nose(beast: dict, pixels: set, z: float) -> Part:
    """The nose: the look's colour for it, or a dot of outline."""
    material = beast.get("nose")
    if material:
        return Part(material, pixels, z=z, tone=0)
    return Part("", pixels, z=z, flat=OUTLINE)


def beast_parts(
    view: str, pose: Pose, body: dict, beast: dict, face: dict, cell: int
) -> list[Part]:
    plan = beast.get("plan", "dog")
    if plan == "bird":
        return _bird(view, pose, body, beast, face, cell)
    return _dog(view, pose, body, beast, face, cell)


def beast_heights(plan: str) -> tuple[int, int]:
    """(chest, top of the head) in pixels above the feet."""
    if plan == "bird":
        return 26, 40  # it flies: the body is high above its shadow
    return 12, 26


def beast_face(plan: str, cell: int) -> tuple[str, int, int]:
    """Where a portrait of it is cut: (view, x, y) of the centre of its head in a cell.

    A human is known by its face, seen from the front; a beast by its profile - the dog's
    tall ears and muzzle, the bird's crest and hooked beak - so its portrait is the head
    of the profile at rest (where _dog and _bird put it), shifted to frame the ears or the
    crest above it and the muzzle or the beak in front."""
    cx, feet = cell / 2, feet_line(cell)
    if plan == "bird":
        head = (cx + 4 + 3, feet - 18 - 6)  # chest_x + 3, body_y - 6
        return "right", round(head[0]), round(head[1] - 3)  # the hood's feathers above
    head = (cx + 6 + 4, feet - 8 - 4 - 7)  # chest_x + 4, body_y - 7
    return "right", round(head[0] + 1), round(head[1] - 3)  # the ears above, muzzle ahead


# A dog ------------------------------------------------------------------------------------


def _dog(view: str, pose: Pose, body: dict, beast: dict, face: dict, cell: int) -> list[Part]:
    """A dog (or a creature built like one): a long body on four short legs, a round head
    with tall ears, a short tail; `wheels = true` puts wheels where the hind legs are."""
    feet = feet_line(cell)
    cx = cell / 2
    fur, front, paws = body["torso"], body["arms"], body["hands"]
    hind, hind_paws, head_mat = body["legs"], body["feet"], body["head"]
    muzzle = beast.get("muzzle", head_mat)
    ears = beast.get("ears", head_mat)
    inner = beast.get("inner_ear")
    belly = beast.get("belly")
    tail_mat = beast.get("tail", fur)
    wheels = beast.get("wheels", False)
    mask = beast.get("mask")
    feathers = beast.get("feathers")
    eyes = face.get("eyes")
    bob, lean = pose.bob, pose.lean
    hx, hy = pose.head
    paw_r, paw_l = _scaled(pose.hand_r, 0.45), _scaled(pose.hand_l, 0.45)
    hind_r, hind_l = _scaled(pose.foot_r, 0.45), _scaled(pose.foot_l, 0.45)
    parts: list[Part] = []
    leg_h = 8.0
    body_y = feet - leg_h - 4 + bob * 0.6
    if view == "right":
        back_x, chest_x = cx - 10 + lean * 0.5, cx + 6 + lean * 0.8
        trunk = capsule(back_x, body_y, chest_x, body_y - 1, 5.2)
        parts.append(Part(fur, trunk, z=20, highlight=points([(back_x + 2, body_y - 4)])))
        if belly:
            parts.append(Part(belly, {q for q in trunk if q[1] >= body_y + 2}, z=20.5))
        # Legs: the far pair behind the body, the near pair in front of it.
        for x, offset, mat, end_mat, z in (
            (chest_x - 2, paw_l, front, paws, 15),
            (back_x + 2, hind_l, hind, hind_paws, 15),
            (chest_x, paw_r, front, paws, 25),
            (back_x + 4, hind_r, hind, hind_paws, 25),
        ):
            is_hind = mat == hind
            px, py = x + offset[0], feet + min(0.0, offset[1])
            if wheels and is_hind:
                parts.append(Part(hind, disc(px, feet - 3.5, 4.2), z=z))
                parts.append(Part(hind_paws, disc(px, feet - 3.5, 1.6), z=z + 0.1, tone=2))
                continue
            parts.append(Part(mat, capsule(x, body_y + 2, px, py - 1.5, 1.8), z=z))
            parts.append(Part(end_mat, disc(px + 0.8, py - 1, 1.6), z=z + 0.1))
        # The tail, short and up.
        parts.append(
            Part(tail_mat, capsule(back_x - 3, body_y - 3, back_x - 6, body_y - 8, 1.3), z=19)
        )
        # The head: round, a muzzle forward, the ears tall.
        head = (chest_x + 4 + hx, body_y - 7 + hy + bob * 0.3)
        parts.append(
            Part(head_mat, disc(*head, 5.0), z=30, highlight=points([(head[0] - 2, head[1] - 3)]))
        )
        parts.append(
            Part(
                muzzle, capsule(head[0] + 2, head[1] + 1.5, head[0] + 5.5, head[1] + 2, 2.2), z=30.5
            )
        )
        parts.append(_nose(beast, points([(head[0] + 7, head[1] + 1)]), z=31))
        ear = polygon(
            [(head[0] - 3, head[1] - 3), (head[0] - 1, head[1] - 11), (head[0] + 1, head[1] - 3)]
        )
        parts.append(Part(ears, ear, z=29))
        if inner:
            parts.append(
                Part(
                    inner,
                    points([(head[0] - 1.2, head[1] - 7), (head[0] - 1.2, head[1] - 6)]),
                    z=29.5,
                )
            )
        if mask:
            parts.append(Part(mask, {q for q in disc(*head, 5.0) if q[0] >= head[0] - 1}, z=30.2))
        if feathers:
            for dx, dy in ((-4, -8), (-6, -5), (-2, -9), (-7, -2)):
                parts.append(
                    Part(
                        feathers,
                        capsule(head[0] - 1, head[1] - 2, head[0] + dx, head[1] + dy, 0.9),
                        z=28.5,
                    )
                )
        if eyes:
            parts.append(Part(eyes, points([(head[0] + 2, head[1] - 1)]), z=32, tone=2))
        return parts
    # Seen from the front (down) or from behind (up).
    facing_us = view == "down"
    trunk_y = body_y + (0 if facing_us else -1)
    trunk = disc(cx + lean * 0.4, trunk_y, 6.0) | disc(cx + lean * 0.4, trunk_y - 3, 5.2)
    parts.append(Part(fur, trunk, z=20, highlight=points([(cx - 3, trunk_y - 6)])))
    if belly and facing_us:
        parts.append(Part(belly, {q for q in trunk if abs(q[0] + 0.5 - cx) < 3}, z=20.5))
    for side, offset, mat, end_mat, z, is_hind in (
        (-1, paw_l, front, paws, 25 if facing_us else 15, False),
        (1, paw_r, front, paws, 25 if facing_us else 15, False),
        (-1, hind_l, hind, hind_paws, 15 if facing_us else 25, True),
        (1, hind_r, hind, hind_paws, 15 if facing_us else 25, True),
    ):
        spread = 5.5 if is_hind else 3.0
        x = cx + side * spread
        px, py = x + offset[0] * 0.6, feet + min(0.0, offset[1]) - (1 if is_hind else 0)
        if wheels and is_hind:
            parts.append(Part(hind, capsule(x, feet - 6, x, feet - 1, 2.2), z=z))
            continue
        parts.append(Part(mat, capsule(x, trunk_y + 3, px, py - 1.5, 1.7), z=z))
        parts.append(Part(end_mat, disc(px, py - 1, 1.6), z=z + 0.1))
    if not facing_us:
        parts.append(Part(tail_mat, capsule(cx, trunk_y - 2, cx + 1, trunk_y - 8, 1.3), z=30))
    head = (cx + hx + lean * 0.3, trunk_y - 11 + hy + bob * 0.3)
    head_z = 30 if facing_us else 22
    parts.append(
        Part(head_mat, disc(*head, 5.4), z=head_z, highlight=points([(head[0] - 2, head[1] - 3)]))
    )
    for side in (-1, 1):
        ear = polygon(
            [
                (head[0] + side * 2, head[1] - 3),
                (head[0] + side * 6, head[1] - 11),
                (head[0] + side * 5.5, head[1] - 2),
            ]
        )
        parts.append(Part(ears, ear, z=head_z - 0.5))
        if inner and facing_us:
            parts.append(Part(inner, points([(head[0] + side * 4.5, head[1] - 6)]), z=head_z - 0.4))
    if facing_us:
        parts.append(Part(muzzle, disc(head[0], head[1] + 2.5, 2.6), z=head_z + 0.5))
        parts.append(_nose(beast, points([(head[0] - 0.5, head[1] + 1.5)]), z=head_z + 1))
        if mask:
            parts.append(Part(mask, disc(*head, 5.4), z=head_z + 0.2))
        if eyes:
            parts.append(
                Part(
                    eyes,
                    points([(head[0] - 2.5, head[1] - 1), (head[0] + 1.5, head[1] - 1)]),
                    z=head_z + 2,
                    tone=2,
                )
            )
    if feathers:
        for dx, dy in ((-6, -7), (-3, -10), (3, -10), (6, -7)):
            parts.append(
                Part(
                    feathers,
                    capsule(head[0], head[1] - 3, head[0] + dx, head[1] + dy, 0.9),
                    z=head_z - 1,
                )
            )
    return parts


# A bird -----------------------------------------------------------------------------------


def _bird(view: str, pose: Pose, body: dict, beast: dict, face: dict, cell: int) -> list[Part]:
    """A bird of prey in flight, high above its shadow: a stout body, a hooked beak,
    the wings spread (the hands are their tips), the talons under it (the feet)."""
    feet = feet_line(cell)
    cx = cell / 2
    plumage, wing, belly = body["torso"], body["arms"], beast.get("belly", body["torso"])
    talon, head_mat = body["feet"], body["head"]
    beak = beast.get("beak", talon)
    hood, heart, scarf = beast.get("hood"), beast.get("heart"), beast.get("scarf")
    tail_mat = beast.get("tail", wing)
    eyes = face.get("eyes")
    bob, lean = pose.bob, pose.lean
    hx, hy = pose.head
    lift = 18.0  # how high it flies above its shadow
    body_y = feet - lift + bob * 0.8
    flap = (pose.hand_r[1] + pose.hand_l[1]) * 0.25 + bob
    parts: list[Part] = []
    if view == "right":
        tail_x, chest_x = cx - 8 + lean * 0.4, cx + 4 + lean * 0.8
        trunk = capsule(tail_x, body_y + 1, chest_x, body_y - 2, 4.6)
        parts.append(Part(plumage, trunk, z=20, highlight=points([(tail_x + 3, body_y - 3)])))
        parts.append(Part(belly, {q for q in trunk if q[1] >= body_y + 1}, z=20.5))
        parts.append(
            Part(
                tail_mat,
                polygon(
                    [
                        (tail_x, body_y - 1),
                        (tail_x - 9, body_y + 3),
                        (tail_x - 8, body_y + 6),
                        (tail_x, body_y + 3),
                    ]
                ),
                z=19,
            )
        )
        # Wings: the far one behind, the near one in front, up or down with the flap.
        for tip, z in ((pose.hand_l, 15), (pose.hand_r, 25)):
            shoulder = (cx - 1 + lean * 0.5, body_y - 3)
            end = (shoulder[0] - 6 + tip[0] * 0.5, shoulder[1] - 9 + tip[1] * 0.4 + flap * 0.5)
            parts.append(
                Part(
                    wing,
                    polygon(
                        [
                            shoulder,
                            end,
                            (end[0] - 4, end[1] + 4),
                            (shoulder[0] - 7, shoulder[1] + 3),
                        ]
                    ),
                    z=z,
                )
            )
        # Talons under it.
        for offset, z in ((pose.foot_l, 15), (pose.foot_r, 25)):
            x = cx - 1 + offset[0] * 0.3
            parts.append(
                Part(talon, capsule(x, body_y + 4, x + 1, body_y + 8 + offset[1] * 0.2, 1.0), z=z)
            )
        head = (chest_x + 3 + hx, body_y - 6 + hy)
        parts.append(
            Part(head_mat, disc(*head, 4.2), z=30, highlight=points([(head[0] - 2, head[1] - 2)]))
        )
        parts.append(
            Part(
                beak,
                polygon(
                    [
                        (head[0] + 3, head[1] - 1),
                        (head[0] + 7, head[1] + 1),
                        (head[0] + 4, head[1] + 3),
                    ]
                ),
                z=31,
            )
        )
        if hood:
            parts.append(Part(hood, {q for q in disc(*head, 4.2) if q[1] < head[1] - 0.5}, z=30.5))
            for dx in (-3, -1, 1):
                parts.append(
                    Part(
                        hood,
                        capsule(head[0] + dx, head[1] - 4, head[0] + dx - 1, head[1] - 8, 0.8),
                        z=30.4,
                    )
                )
        if heart:
            parts.append(Part(heart, points([(head[0] + 1, head[1] - 2)]), z=30.8, tone=2))
        if scarf:
            parts.append(
                Part(scarf, capsule(chest_x - 1, body_y - 3, chest_x + 1, body_y, 1.8), z=29)
            )
        if eyes:
            parts.append(Part(eyes, points([(head[0] + 2, head[1])]), z=32, tone=2))
        return parts
    facing_us = view == "down"
    trunk = disc(cx + lean * 0.4, body_y, 5.2) | disc(cx + lean * 0.4, body_y + 3, 4.4)
    parts.append(Part(plumage, trunk, z=20, highlight=points([(cx - 2, body_y - 4)])))
    if facing_us:
        parts.append(
            Part(
                belly,
                {q for q in trunk if abs(q[0] + 0.5 - cx) < 2.5 and q[1] > body_y - 2},
                z=20.5,
            )
        )
    else:
        parts.append(
            Part(
                tail_mat,
                polygon(
                    [
                        (cx - 3, body_y + 5),
                        (cx + 3, body_y + 5),
                        (cx + 2, body_y + 12),
                        (cx - 2, body_y + 12),
                    ]
                ),
                z=19,
            )
        )
    for side, tip in ((-1, pose.hand_l), (1, pose.hand_r)):
        shoulder = (cx + side * 3.5, body_y - 2)
        end = (shoulder[0] + side * 15 + tip[0] * 0.3, shoulder[1] - 5 + tip[1] * 0.3 + flap * 0.6)
        wing_shape = polygon(
            [
                shoulder,
                end,
                (end[0] - side * 2, end[1] + 5),
                (shoulder[0] + side * 2, shoulder[1] + 5),
            ]
        )
        parts.append(Part(wing, wing_shape, z=18 if facing_us else 24))
    for side, offset in ((-1, pose.foot_l), (1, pose.foot_r)):
        x = cx + side * 2 + offset[0] * 0.2
        parts.append(
            Part(talon, capsule(x, body_y + 6, x, body_y + 9 + offset[1] * 0.2, 0.9), z=21)
        )
    head = (cx + hx + lean * 0.3, body_y - 7 + hy)
    head_z = 30 if facing_us else 22
    parts.append(
        Part(head_mat, disc(*head, 4.4), z=head_z, highlight=points([(head[0] - 2, head[1] - 2)]))
    )
    if hood:
        parts.append(
            Part(
                hood,
                {q for q in disc(*head, 4.4) if q[1] < head[1] + (0 if facing_us else 3)},
                z=head_z + 0.3,
            )
        )
        for dx in (-2, 0, 2):
            parts.append(
                Part(
                    hood,
                    capsule(head[0] + dx, head[1] - 4, head[0] + dx * 1.5, head[1] - 9, 0.8),
                    z=head_z + 0.2,
                )
            )
    if facing_us:
        if heart:
            parts.append(
                Part(heart, points([(head[0] - 0.5, head[1] - 2)]), z=head_z + 0.6, tone=2)
            )
        parts.append(
            Part(
                beak,
                polygon(
                    [
                        (head[0] - 1.5, head[1] + 1),
                        (head[0] + 1.5, head[1] + 1),
                        (head[0], head[1] + 4),
                    ]
                ),
                z=head_z + 1,
            )
        )
        if eyes:
            parts.append(
                Part(
                    eyes,
                    points([(head[0] - 2.5, head[1] - 0.5), (head[0] + 1.5, head[1] - 0.5)]),
                    z=head_z + 2,
                    tone=2,
                )
            )
        if scarf:
            parts.append(
                Part(scarf, capsule(cx - 3, body_y - 3, cx + 3, body_y - 3, 1.5), z=head_z - 0.5)
            )
    return parts
