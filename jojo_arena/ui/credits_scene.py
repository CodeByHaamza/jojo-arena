"""Credits and rights: who made the game, what it is (an unofficial fan game), what it
holds (everything drawn and played by its own code), and what the player's sound pack
holds, with where each group of its files comes from and whose it is (the pack's own
`credits.toml`, see ui/sound_pack.py).

Up/down scroll, back returns to the main menu.
"""

from __future__ import annotations

import pygame

from jojo_arena.context import GameContext
from jojo_arena.engine import font, i18n, music
from jojo_arena.engine.scene import Scene
from jojo_arena.ui import sound_pack, text
from jojo_arena.ui.backdrop import MenuBackdrop
from jojo_arena.ui.labels import menu_key
from jojo_arena.ui.widgets import DIM, GOLD, WHITE, draw_box, draw_hints

BOX = pygame.Rect(16, 34, 448, 208)
WIDTH = BOX.w - 20
LINE_H = 10
STEP = 3  # lines scrolled per press


def credit_lines(pack_sources: list[dict] | None) -> list[tuple[str, tuple]]:
    """The page, as (text, colour) lines already wrapped to the box."""
    lines: list[tuple[str, tuple]] = []

    def para(title: str, body: str) -> None:
        if lines:
            lines.append(("", WHITE))
        lines.append((title, GOLD))
        for row in font.wrap(body, WIDTH):
            lines.append((row, WHITE))

    para(text.CREDITS_GAME_TITLE, text.CREDITS_GAME)
    para(text.CREDITS_RIGHTS_TITLE, text.CREDITS_RIGHTS)
    para(text.CREDITS_MADE_TITLE, text.CREDITS_MADE)
    if pack_sources is None:
        para(text.CREDITS_PACK_TITLE, text.CREDITS_NO_PACK)
    elif not pack_sources:
        para(text.CREDITS_PACK_TITLE, text.CREDITS_PACK_UNKNOWN)
    else:
        para(text.CREDITS_PACK_TITLE, text.CREDITS_PACK)
        english = i18n.language() == "en"
        for source in pack_sources:
            what = source.get("what_en" if english else "what") or source.get("what", "")
            lines.append(("", WHITE))
            for row in font.wrap(what, WIDTH):
                lines.append((row, GOLD))
            for key in ("source", "rights"):
                value = source.get(f"{key}_en" if english else key) or source.get(key, "")
                if value:
                    for row in font.wrap(value, WIDTH - 8):
                        lines.append(("  " + row, DIM))
    return lines


class CreditsScene(Scene):
    def __init__(self, ctx: GameContext) -> None:
        super().__init__()
        music.request("menu")
        self.ctx = ctx
        self.backdrop = MenuBackdrop()
        self.lines = credit_lines(sound_pack.pack_credits(sound_pack.pack_dir(ctx.controls_path)))
        self.top = 0
        self.tick = 0
        self.hints = [
            (f"{menu_key('up', ctx.inputs)} {menu_key('down', ctx.inputs)}", text.HINT_SCROLL),
            (menu_key("back", ctx.inputs), text.HINT_BACK),
        ]

    @property
    def visible(self) -> int:
        return (BOX.h - 12) // LINE_H

    def update(self) -> None:
        self.tick += 1
        frame = self.ctx.read_menu()
        step = frame.presses("down") - frame.presses("up")
        last = max(0, len(self.lines) - self.visible)
        self.top = min(last, max(0, self.top + step * STEP))
        if frame.was_pressed("back") or frame.was_pressed("confirm"):
            from jojo_arena.ui.main_menu import MainMenuScene

            self.ctx.scenes.switch(MainMenuScene(self.ctx, cursor="credits"))

    def draw(self, surface: pygame.Surface) -> None:
        self.backdrop.draw(surface, self.tick)
        width, height = surface.get_size()
        font.draw(surface, text.CREDITS_TITLE, (width // 2, 6), GOLD, scale=2, align="center")
        draw_box(surface, BOX)
        y = BOX.y + 6
        for row, color in self.lines[self.top : self.top + self.visible]:
            font.draw(surface, row, (BOX.x + 10, y), color)
            y += LINE_H
        if self.top + self.visible < len(self.lines):
            font.draw(surface, "v", (BOX.right - 10, BOX.bottom - 10), DIM)
        draw_hints(surface, self.hints, (width // 2, height - 14))
