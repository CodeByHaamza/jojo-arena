"""What the fight's camera looks at.

At rest it frames both fighters, a little closer when they are close. A big blow, a
guard break or a clash snaps it onto the impact for a moment; a super, a time stop and a
K.O. hold it on whoever matters; a shot made to be watched (`camera` in its kit data) is
kept in the frame, or ridden all the way to its target. Everything is a short focus: the
players always get the whole arena back within a second.
"""

from __future__ import annotations

from jojo_arena.combat.events import Event
from jojo_arena.engine.camera import Camera

REST_MARGIN = 64  # px kept around the fighters when framing them
REST_MAX_ZOOM = 1.2  # never closer than this in plain play
FOLLOW_LEAD_F = 10  # a followed shot is watched where it will be this many steps ahead
ARRIVAL = 72  # px: a followed shot this close to its target hands the camera to the target
# Watching a replay as a film: closer at rest, every focus a little tighter.
CINEMA_MAX_ZOOM = 1.45
CINEMA_MARGIN = 50
CINEMA_PUSH = 1.2
CINEMA_ZOOM_CAP = 2.4


class FightCamera:
    def __init__(self, size: tuple[int, int]) -> None:
        self.camera = Camera(size)
        self.cinema = False  # a replay watched as a film (see fight_scene)

    def _zoom(self, zoom: float) -> float:
        return min(CINEMA_ZOOM_CAP, zoom * CINEMA_PUSH) if self.cinema else zoom

    def _focus(self, at, zoom: float, frames: int, priority: int) -> None:
        self.camera.focus(at, self._zoom(zoom), frames, priority)

    @property
    def enabled(self) -> bool:
        return self.camera.enabled

    @enabled.setter
    def enabled(self, value: bool) -> None:
        self.camera.enabled = value

    def on_events(self, events: list[Event], match, chest) -> None:
        """React to what just happened. `chest(index)` is a fighter's chest offset."""
        for event in events:
            if event.pos is None:
                continue
            at = event.pos + chest(event.fighter)
            if event.kind == "ko":
                self._focus(at, 2.0, 100, priority=5)
            elif event.kind == "time_stop":
                self._focus(at, 1.5, 45, priority=3)
            elif event.kind == "hha":
                self._focus(at, 1.75, 30, priority=4)
            elif event.kind in ("clash_win", "clash_tie", "guard_break", "delayed_hits"):
                self._focus(at, 1.5, 16, priority=2)
            elif event.kind == "hit" and event.value >= 80:
                self._focus(at, 1.4, 12, priority=1)
            elif event.kind == "explosion":
                self._focus(event.pos, 1.35, 14, priority=1)
            elif event.kind == "collapse":
                self._focus(event.pos, 1.45, 30, priority=3)

    def update(self, match, chest, hidden) -> None:
        camera = self.camera
        if match.super_user is not None:
            user = match.fighters[match.super_user]
            camera.focus(user.pos + chest(user.index), 1.75, 2, priority=4)
        points = [f.pos + chest(f.index) for f in match.fighters if not hidden(f)]
        for shot in match.projectiles:
            mode = shot.defn.camera
            if not mode or not shot.alive:
                continue
            ahead = shot.pos + shot.velocity * FOLLOW_LEAD_F
            if mode == "follow":
                target = match.fighters[1 - shot.owner]
                if shot.pos.distance_to(target.pos) < ARRIVAL:
                    # The shots close in: watch them riddle the target, closer.
                    camera.follow(target.pos + chest(target.index), 2.0)
                else:
                    camera.follow(ahead, 1.75)
                break
            points.append(ahead)  # "frame": the shot stays in sight
        if self.cinema:
            camera.frame(points, margin=CINEMA_MARGIN, max_zoom=CINEMA_MAX_ZOOM)
        else:
            camera.frame(points, margin=REST_MARGIN, max_zoom=REST_MAX_ZOOM)
        camera.update()

    def reset(self) -> None:
        """Back to the whole arena at once (a cutscene or a duel screen takes over)."""
        size = (self.camera.width, self.camera.height)
        enabled = self.camera.enabled
        self.camera = Camera(size)
        self.camera.enabled = enabled
        # (the cinema flag stays: it belongs to the scene, not to one shot)
