"""Low-resolution render target scaled to the window with nearest-neighbour filtering.

Everything is drawn on a small internal surface, then blown up by the largest
integer factor that fits the window, centered with black bars.

A scene with a camera (engine/camera.py) draws its world on `surface` and what must not
move with it (a HUD) on `overlay`: the world is blown up through the camera, at a whole
number of window pixels per pixel, and the overlay on top at the plain scale.
"""

from __future__ import annotations

import pygame

from jojo_arena.engine.camera import Camera, pixel_layout, view_edges, window_to_picture

BLACK = (0, 0, 0)


def compute_viewport(
    window_size: tuple[int, int], internal_size: tuple[int, int]
) -> tuple[int, pygame.Rect]:
    """Return (scale, destination rect) for the internal surface inside the window."""
    win_w, win_h = window_size
    int_w, int_h = internal_size
    scale = max(1, min(win_w // int_w, win_h // int_h))
    width, height = int_w * scale, int_h * scale
    return scale, pygame.Rect((win_w - width) // 2, (win_h - height) // 2, width, height)


def best_window_scale(
    desktop_size: tuple[int, int], internal_size: tuple[int, int], margin: tuple[int, int]
) -> int:
    """Largest integer scale whose window still fits the desktop minus a margin."""
    usable_w = desktop_size[0] - margin[0]
    usable_h = desktop_size[1] - margin[1]
    return max(1, min(usable_w // internal_size[0], usable_h // internal_size[1]))


class Display:
    # Room left for the title bar and taskbar when picking the windowed size.
    WINDOW_MARGIN = (0, 120)

    def __init__(
        self, title: str, internal_size: tuple[int, int], fullscreen: bool = False
    ) -> None:
        self.internal_size = internal_size
        self.surface = pygame.Surface(internal_size)
        pygame.display.set_caption(title)
        desktop = pygame.display.get_desktop_sizes()[0]
        scale = best_window_scale(desktop, internal_size, self.WINDOW_MARGIN)
        self.windowed_size = (internal_size[0] * scale, internal_size[1] * scale)
        self.fullscreen = fullscreen
        self._scaled: pygame.Surface | None = None
        self._overlay_scaled: pygame.Surface | None = None
        # What a scene with a camera draws over its world (see begin_overlay).
        self.overlay = pygame.Surface(internal_size, pygame.SRCALPHA)
        self.overlay_used = False
        self._merged = False
        self.camera: Camera | None = None  # set by the scene that has one, else None
        self._apply_mode()

    def _apply_mode(self) -> None:
        if self.fullscreen:
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)

    def toggle_fullscreen(self) -> None:
        self.fullscreen = not self.fullscreen
        self._apply_mode()

    def begin_overlay(self) -> pygame.Surface:
        """A clean overlay for this frame, for a scene that draws one. A scene that does
        not call it draws everything on `surface`, as before."""
        self.overlay.fill((0, 0, 0, 0))
        self.overlay_used = True
        self._merged = False
        return self.overlay

    def end_overlay(self) -> None:
        """The scene stopped using the overlay (it left, or its camera did)."""
        self.overlay_used = False
        self.camera = None

    def _moving(self) -> bool:
        return self.camera is not None and not self.camera.at_rest

    def present(self) -> None:
        window = pygame.display.get_surface()
        self.compose(window, *compute_viewport(window.get_size(), self.internal_size))
        pygame.display.flip()

    def compose(self, target: pygame.Surface, scale: int, dest: pygame.Rect) -> None:
        """The frame on `target`: the window, or a picture for a screenshot."""
        if not self._moving() and self.overlay_used and not self._merged:
            self.surface.blit(self.overlay, (0, 0))  # cheap: both at the small size
            self._merged = True
        target.fill(BLACK)
        if self._moving():
            self._blit_camera(target, scale, dest)
        else:
            if self._scaled is None or self._scaled.get_size() != dest.size:
                self._scaled = pygame.Surface(dest.size)
            pygame.transform.scale(self.surface, dest.size, self._scaled)
            target.blit(self._scaled, dest)
        if self._moving() and self.overlay_used:
            if self._overlay_scaled is None or self._overlay_scaled.get_size() != dest.size:
                self._overlay_scaled = pygame.Surface(dest.size, pygame.SRCALPHA)
            pygame.transform.scale(self.overlay, dest.size, self._overlay_scaled)
            target.blit(self._overlay_scaled, dest)

    def _blit_camera(self, target: pygame.Surface, scale: int, dest: pygame.Rect) -> None:
        camera = self.camera
        width, height = self.internal_size
        pixel, left, top, view_w, view_h = pixel_layout(
            self.internal_size, scale, camera.center, camera.zoom
        )
        ix, iy = int(left), int(top)
        cut_w, cut_h = view_edges(view_w, view_h)
        cut = self.surface.subsurface((ix, iy, min(cut_w, width - ix), min(cut_h, height - iy)))
        size = (cut.get_width() * pixel, cut.get_height() * pixel)
        grown = pygame.transform.scale(cut, size)
        offset = (round((left - ix) * pixel), round((top - iy) * pixel))
        target.set_clip(dest)
        target.blit(grown, (dest.x - offset[0], dest.y - offset[1]))
        target.set_clip(None)

    def snapshot(self, scale: int = 1) -> pygame.Surface:
        """The frame as the window shows it, at `scale` times the internal size."""
        width, height = self.internal_size
        picture = pygame.Surface((width * scale, height * scale))
        self.compose(picture, scale, picture.get_rect())
        return picture

    def window_to_internal(self, pos: tuple[int, int]) -> tuple[int, int]:
        """A window point on the picture: on the world under the camera, when it moves."""
        window = pygame.display.get_surface()
        scale, dest = compute_viewport(window.get_size(), self.internal_size)
        if self._moving():
            x, y = window_to_picture(
                (pos[0] - dest.x, pos[1] - dest.y),
                scale,
                self.camera.center,
                self.camera.zoom,
                self.internal_size,
            )
            return int(x), int(y)
        return (pos[0] - dest.x) // scale, (pos[1] - dest.y) // scale
