"""A camera over a low-resolution picture: framing, short focuses, following a point.

The picture is always drawn whole at its own resolution; the camera only says which part
of it the window shows, and how big. It is applied when the picture is blown up to the
window (engine/display.py), at a whole number of window pixels per picture pixel, so a
zoom never makes uneven pixels: at x4, a 1.25 zoom is 5 window pixels per pixel.

It knows nothing of fights: a scene tells it what to frame (`frame`), what to look at
for a while (`focus`) and what to follow while it moves (`follow`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from jojo_arena.engine.geometry import Vec2

# How fast the camera catches up with where it should be, per step (0..1).
MOVE_EASE = 0.14
ZOOM_EASE = 0.12
FOCUS_EASE = 0.3  # a focus snaps in faster: it answers a blow


@dataclass
class _Focus:
    point: Vec2
    zoom: float
    frames: int
    priority: int


class Camera:
    def __init__(self, size: tuple[int, int]) -> None:
        self.width, self.height = size
        self.center = Vec2(self.width / 2, self.height / 2)
        self.zoom = 1.0
        self.enabled = True
        self._framed = (self.center.copy(), 1.0)
        self._focus: _Focus | None = None
        self._follow: tuple[Vec2, float] | None = None

    # What to look at -----------------------------------------------------------------

    def frame(self, points: list[Vec2], margin: float = 40, max_zoom: float = 1.25) -> None:
        """The resting view: every point inside, with a margin, no closer than max_zoom."""
        if not points:
            self._framed = (Vec2(self.width / 2, self.height / 2), 1.0)
            return
        xs = [p.x for p in points]
        ys = [p.y for p in points]
        span_w = max(xs) - min(xs) + 2 * margin
        span_h = max(ys) - min(ys) + 2 * margin
        zoom = min(self.width / max(span_w, 1), self.height / max(span_h, 1), max_zoom)
        center = Vec2((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2)
        self._framed = (center, max(1.0, zoom))

    def focus(self, point: Vec2, zoom: float, frames: int, priority: int = 0) -> None:
        """Look at a point for a while (a blow, a super). A weaker focus does not replace
        a stronger one that is still running."""
        current = self._focus
        if current is not None and current.frames > 0 and current.priority > priority:
            return
        self._focus = _Focus(point.copy(), zoom, frames, priority)

    def follow(self, point: Vec2, zoom: float) -> None:
        """Follow something that moves: asked again every step, it stops when not asked."""
        self._follow = (point.copy(), zoom)

    # Moving ---------------------------------------------------------------------------

    def target(self) -> tuple[Vec2, float, float]:
        """Where the camera is heading: center, zoom, and how fast it gets there."""
        if self._follow is not None:
            return self._follow[0], self._follow[1], FOCUS_EASE
        if self._focus is not None and self._focus.frames > 0:
            return self._focus.point, self._focus.zoom, FOCUS_EASE
        center, zoom = self._framed
        return center, zoom, MOVE_EASE

    def update(self) -> None:
        if not self.enabled:
            self.center = Vec2(self.width / 2, self.height / 2)
            self.zoom = 1.0
            self._focus, self._follow = None, None
            return
        center, zoom, ease = self.target()
        self.zoom += (zoom - self.zoom) * max(ease, ZOOM_EASE)
        if abs(self.zoom - zoom) < 0.004:
            self.zoom = zoom
        self.zoom = max(1.0, self.zoom)
        self.center = self.center + (center - self.center) * ease
        if self.center.distance_to(center) < 0.05:
            self.center = center.copy()
        self.center = self._clamped(self.center, self.zoom)
        if self._focus is not None:
            self._focus.frames -= 1
            if self._focus.frames <= 0:
                self._focus = None
        self._follow = None

    def _clamped(self, center: Vec2, zoom: float) -> Vec2:
        half_w, half_h = self.width / zoom / 2, self.height / zoom / 2
        return Vec2(
            min(max(center.x, half_w), self.width - half_w),
            min(max(center.y, half_h), self.height - half_h),
        )

    @property
    def at_rest(self) -> bool:
        """Showing the whole picture: nothing to do when blowing it up."""
        return self.zoom <= 1.0 and self.center == Vec2(self.width / 2, self.height / 2)


def pixel_layout(
    size: tuple[int, int], scale: int, center: Vec2, zoom: float
) -> tuple[int, float, float, float, float]:
    """How a camera view lands on a window blown up `scale` times: (window pixels per
    picture pixel, left, top, width, height of the part shown, in picture pixels). The
    zoom is rounded so that a picture pixel is a whole number of window pixels."""
    width, height = size
    pixel = max(scale, round(scale * max(1.0, zoom)))
    view_w, view_h = width * scale / pixel, height * scale / pixel
    left = min(max(center.x - view_w / 2, 0.0), width - view_w)
    top = min(max(center.y - view_h / 2, 0.0), height - view_h)
    return pixel, left, top, view_w, view_h


def window_to_picture(
    pos: tuple[float, float], scale: int, center: Vec2, zoom: float, size: tuple[int, int]
) -> tuple[float, float]:
    """A point of the shown area (in window pixels from its corner) back on the picture."""
    pixel, left, top, _, _ = pixel_layout(size, scale, center, zoom)
    return left + pos[0] / pixel, top + pos[1] / pixel


def view_edges(view_w: float, view_h: float) -> tuple[int, int]:
    """Whole picture pixels to cut to cover a view starting anywhere inside a pixel."""
    return math.ceil(view_w) + 1, math.ceil(view_h) + 1
