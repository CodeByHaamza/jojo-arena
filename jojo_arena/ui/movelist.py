"""Move list: every move of a character with its input, name and a short explanation.

Built from the kit data (labels and infos in characters/<id>.toml) and from the
player's controls, so the keys shown are the ones this player really uses.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from jojo_arena.characters import FighterDef
from jojo_arena.combat.rules import Rules
from jojo_arena.controls import PlayerControls
from jojo_arena.engine import font
from jojo_arena.engine.actions import InputFrame
from jojo_arena.engine.input import InputManager
from jojo_arena.engine.sprites import shade
from jojo_arena.ui import text
from jojo_arena.ui.labels import action_label, device_label, menu_key, move_label
from jojo_arena.ui.widgets import (
    BORDER,
    DIM,
    GOLD,
    WHITE,
    draw_caps,
    draw_hints,
    draw_wrapped,
    veil,
)

STANCE_SLOTS = ("light", "heavy", "heavy_alt", "special", "special_alt")
VARIANTS = {"heavy_alt": "heavy", "special_alt": "special"}  # a direction + this button
NAME_X = 128
SCREEN = (480, 270)
TOP = 64


@dataclass(frozen=True)
class MoveEntry:
    keys: tuple[str, ...]  # key caps, pressed together (none for passive rules)
    name: str
    info: str = ""
    sequence: bool = False  # the keys are pressed one after the other (a chain)


@dataclass(frozen=True)
class MovePage:
    title: str
    entries: tuple[MoveEntry, ...]
    note: str = ""  # shown under the entries
    part: int = 1  # a page too long for the screen is cut in parts: this one...
    parts: int = 1  # ...out of so many


ENTRY_GAP = 7
BOTTOM_MARGIN = 30  # room kept for the hints at the bottom


def entry_height(entry: MoveEntry, width: int) -> int:
    lines = len(font.wrap(entry.info, width - NAME_X - 16)) if entry.info else 0
    return 11 + 10 * lines + ENTRY_GAP


def tab_slide(offsets: list[int], widths: list[int], current: int, left: int, right: int) -> int:
    """How far the tab row has to slide left so tab `current` is fully in view.

    Zero while every tab fits; it only ever slides as far as it has to, so the first
    tabs stay put until the row really is too wide.
    """
    if not offsets:
        return 0
    slide = max(0, offsets[current] + widths[current] - right)
    return min(slide, max(0, offsets[current] - left))


def paginate(pages: list[MovePage], size: tuple[int, int]) -> list[MovePage]:
    """Cut the pages whose entries run past the bottom of the screen into parts."""
    width, height = size
    room = height - BOTTOM_MARGIN - TOP
    result: list[MovePage] = []
    for page in pages:
        chunks: list[list[MoveEntry]] = [[]]
        used = 0
        for entry in page.entries:
            needed = entry_height(entry, width)
            if chunks[-1] and used + needed > room:
                chunks.append([])
                used = 0
            chunks[-1].append(entry)
            used += needed
        for i, chunk in enumerate(chunks):
            note = page.note if i == len(chunks) - 1 else ""
            result.append(MovePage(page.title, tuple(chunk), note, i + 1, len(chunks)))
    return result


def _bars(amount: float) -> str:
    """A Heart Heat cost in bars: "1/2 BARRE", "1 BARRE", "2 BARRES"."""
    if amount < 1:
        return f"1/{round(1 / amount)} {text.BAR}"
    if amount == 1:
        return text.BARS_ONE
    return text.BARS_MANY.format(n=round(amount))


def _info(move) -> str:
    """A move's line in the list, with its Hamon cost in front when it has one."""
    tag = ""
    if move.hamon_cost:
        tag = text.HAMON_TAG.format(cost=move.hamon_cost)
    elif move.blood_cost:
        tag = text.BLOOD_TAG.format(cost=move.blood_cost)
    if tag:
        return f"{tag} - {move.info}" if move.info else tag
    return move.info


def build_pages(
    fdef: FighterDef, player: PlayerControls, rules: Rules, inputs: InputManager | None = None
) -> list[MovePage]:
    kit = fdef.kit

    def key(action: str) -> str:
        return action_label(player, action, inputs)

    pages: list[MovePage] = []
    for stance_name, stance in kit.stances.items():
        entries = []
        for slot in STANCE_SLOTS:
            move = stance.moves.get(slot)
            if move is None:
                continue
            keys = (text.DIRECTION, key(VARIANTS[slot])) if slot in VARIANTS else (key(slot),)
            entries.append(MoveEntry(keys, move.label or slot.upper(), _info(move)))
            charged = stance.moves.get(move.boosted) if move.boosted else None
            if charged is not None:
                # Charged by the style button first: the same input, its stronger version.
                charged_keys = (key("stand"), *keys)
                entries.append(
                    MoveEntry(charged_keys, charged.label or charged.name, _info(charged), True)
                )
            if move.counter and move.counter in stance.moves:
                # The answer of a counter comes out on its own, when struck.
                answer = stance.moves[move.counter]
                entries.append(
                    MoveEntry((text.WHEN_STRUCK,), answer.label or answer.name, _info(answer), True)
                )
            # A chain, once the previous blow connects: the same button again, or - for
            # a branching chain - whichever button is pressed next.
            queue, seen = [((key(slot),), move)], {move.name}
            while queue:
                presses, link = queue.pop(0)
                steps = dict(link.chains)  # branching: a button each
                if link.chain:
                    steps.setdefault(slot, link.chain)
                for next_slot, name in steps.items():
                    following = stance.moves.get(name)
                    if following is None or following.name in seen or len(presses) >= 5:
                        continue
                    seen.add(following.name)
                    keys = presses + (key(next_slot),)
                    label = following.label or following.name
                    entries.append(MoveEntry(keys, label, _info(following), True))
                    queue.append((keys, following))
        if entries:
            title = kit.stance_labels.get(stance_name, stance_name.upper())
            pages.append(MovePage(title, tuple(entries)))

    supers = []
    for slot, cost in (("hha", rules.hha_cost), ("gha", rules.gha_cost)):
        # Shared with every stance, unless a stance brings its own (awakened Kars does
        # not open with the blade storm any more): then both are listed, the stance's
        # one marked with its tag.
        variants = [(None, kit.shared_moves.get(slot))]
        variants += [
            (name, stance.moves[slot])
            for name, stance in kit.stances.items()
            if slot in stance.moves
        ]
        for stance_name, move in variants:
            if move is None:
                continue
            info = f"{_bars(cost / rules.hh_bar)} - {move.info}" if move.info else ""
            tag = kit.stance_tags.get(stance_name or "", "")
            if tag:
                info = f"[{tag}] {info}" if info else f"[{tag}]"
            keys = (text.DIRECTION, key("heart_heat")) if slot == "gha" else (key("heart_heat"),)
            supers.append(MoveEntry(keys, move.label or slot.upper(), info))
            charged = (
                kit.move(stance_name or kit.base_stance_name, move.boosted)
                if move.boosted
                else None
            )
            if charged is not None:
                charged_keys = (key("stand"), *keys)
                supers.append(
                    MoveEntry(charged_keys, charged.label or charged.name, _info(charged), True)
                )
            # An ultimate can be a counter too: its answer comes out when struck.
            answer = kit.move(kit.base_stance_name, move.counter) if move.counter else None
            if answer is not None:
                supers.append(
                    MoveEntry((text.WHEN_STRUCK,), answer.label or answer.name, _info(answer), True)
                )
    if supers:
        note = text.SYS_SUPER_INFO if len(supers) == 2 else ""
        awakening = kit.awakening
        if awakening is not None:
            info = f"{_bars(awakening.hh_cost / rules.hh_bar)} - {awakening.info}"
            supers.append(MoveEntry((key("power_up"),), awakening.label, info))
        pages.append(MovePage(text.PAGE_SUPER, tuple(supers), note))

    wrapped = kit.prop_hold != "hands"  # hair or tendrils carry it, not hands
    if wrapped:
        prop_info, swing_info = text.SYS_PROP_INFO_WRAPPED, text.SYS_PROP_SWING_INFO_WRAPPED
    else:
        prop_info = text.SYS_PROP_INFO if fdef.stand_sprite else text.SYS_PROP_INFO_HANDS
        swing_info = text.SYS_PROP_SWING_INFO
    stand_info = text.SYS_STYLE_INFO
    stand_label = text.SYS_STAND
    if fdef.stand_name:
        stand_info = text.SYS_STAND_INFO.format(stand=fdef.stand_name)
    if kit.style == "stance_cycle":
        # Not a Stand: someone this character calls in. Name them, in order.
        friends = [
            kit.stance_tags.get(name) or kit.stance_labels.get(name, name.upper())
            for name in kit.style_params.get("stances", [])[1:]
        ]
        stand_info = text.SYS_CYCLE_INFO.format(names=", ".join(friends))
        stand_label = text.SYS_CALL
    basics = [
        MoveEntry((move_label(player),), text.SYS_MOVE, text.SYS_MOVE_INFO),
        MoveEntry((key("guard"),), text.SYS_GUARD, text.SYS_GUARD_INFO),
        MoveEntry((key("dash"),), text.SYS_DASH, text.SYS_DASH_INFO),
        MoveEntry((key("pose"),), text.SYS_POSE, text.SYS_POSE_INFO),
        MoveEntry((key("pose"),), text.SYS_PROP, prop_info),
        MoveEntry((key("heavy"),), text.SYS_PROP_SWING, swing_info),
    ]
    if kit.pose_counter:
        # Posing calls the opponent's next move: right, it is answered at once.
        answer = kit.move(kit.base_stance_name, kit.pose_counter)
        entry = MoveEntry((key("pose"),), answer.label or answer.name, _info(answer))
        basics.insert(4, entry)
    if kit.breathes:
        basics.insert(1, MoveEntry((key("stand"),), text.SYS_BREATH, text.SYS_BREATH_INFO))
    if kit.style == "vampire":
        basics.insert(1, MoveEntry((key("stand"),), text.SYS_FREEZE, text.SYS_FREEZE_INFO))
        basics.insert(2, MoveEntry((), text.SYS_BLOOD, text.SYS_BLOOD_INFO))
    elif len(kit.stances) > 1:
        basics.insert(1, MoveEntry((key("stand"),), stand_label, stand_info))
    elif kit.style == "move":
        # The style button starts a move of its own (a weapon spun, a charge).
        styled = kit.move(kit.base_stance_name, kit.style_params.get("move", "style"))
        if styled is not None:
            entry = MoveEntry((key("stand"),), styled.label or styled.name, _info(styled))
            basics.insert(1, entry)
    if kit.style_params.get("remote"):
        secs = f"{rules.remote_hold_f / 60:.1f}".replace(".", ",")
        stand = fdef.stand_name or text.SYS_STAND
        remote_info = text.SYS_REMOTE_INFO.format(secs=secs, stand=stand)
        basics.insert(2, MoveEntry((key("stand"),), text.SYS_REMOTE, remote_info))
    pages.append(MovePage(text.PAGE_BASICS, tuple(basics)))

    flash = text.SYS_FLASH_INFO.format(cost=_bars(rules.flash_cancel_cost / rules.hh_bar))
    resolve = text.SYS_RESOLVE_INFO.format(
        threshold=round(rules.resolve_threshold * 100),
        bonus=round(rules.resolve_damage_bonus * 100),
    )
    technique = [
        MoveEntry((key("guard"),), text.SYS_FLASH, flash),
        MoveEntry((text.SYS_CLASH_KEYS,), text.SYS_CLASH, text.SYS_CLASH_INFO),
        MoveEntry((), text.SYS_GUARD_BREAK, text.SYS_GUARD_BREAK_INFO),
        MoveEntry((), text.SYS_RESOLVE, resolve),
    ]
    pages.append(MovePage(text.PAGE_TECH, tuple(technique)))
    return pages


class MoveListPanel:
    """Full-screen move list over whatever is behind. Left/right turns the pages."""

    def __init__(
        self,
        fdef: FighterDef,
        player: PlayerControls,
        rules: Rules,
        player_name: str = "",
        inputs: InputManager | None = None,
    ) -> None:
        self.fdef = fdef
        self.pages = paginate(build_pages(fdef, player, rules, inputs), SCREEN)
        self.page = 0
        self.owner = f"{player_name or text.P1} - {device_label(player)}"
        self.hints = [
            ("←→", text.HINT_PAGE),
            (menu_key("back", inputs), text.HINT_CLOSE),
        ]

    def handle(self, frame: InputFrame) -> bool:
        """Read one step of menu input. Returns False once the panel is closed."""
        step = int(frame.was_pressed("right")) - int(frame.was_pressed("left"))
        if step:
            self.page = (self.page + step) % len(self.pages)
        closing = ("back", "info", "pause", "confirm")
        return not any(frame.was_pressed(action) for action in closing)

    def draw(self, surface: pygame.Surface) -> None:
        width, height = surface.get_size()
        surface.blit(veil((width, height), (8, 6, 18, 242)), (0, 0))
        fdef = self.fdef
        name_scale = 2 if font.text_width(fdef.name, 2) < 280 else 1
        font.draw(surface, fdef.name, (16, 8), shade(fdef.color, 50), scale=name_scale)
        if fdef.stand_name:
            font.draw(surface, f"{text.STAND_LABEL} : {fdef.stand_name}", (16, 29), fdef.aura)
        font.draw(surface, text.MOVE_LIST, (width - 16, 8), GOLD, align="right")
        font.draw(surface, self.owner, (width - 16, 20), DIM, align="right")

        # Tabs: one per page; the parts of a long page share their tab. A character with
        # several stances has more tabs than the screen is wide, so the row slides to
        # keep the open one in view.
        shown = self.pages[self.page]
        tabs = [page for page in self.pages if page.part == 1]
        labels = [
            f"{page.title} {shown.part}/{shown.parts}"
            if page.title == shown.title and shown.parts > 1
            else page.title
            for page in tabs
        ]
        widths = [font.text_width(label) for label in labels]
        offsets, x = [], 16
        for w in widths:
            offsets.append(x)
            x += w + 12
        here = next(i for i, page in enumerate(tabs) if page.title == shown.title)
        slide = tab_slide(offsets, widths, here, 16, width - 16)
        for i in range(len(tabs)):
            x = offsets[i] - slide
            if x + widths[i] < 16 or x > width - 16:
                continue
            current = i == here
            rect = font.draw(surface, labels[i], (x, 44), GOLD if current else DIM)
            if current:
                surface.fill(GOLD, (rect.x, rect.bottom + 1, rect.width, 2))
        surface.fill(BORDER, (16, 58, width - 32, 1))

        y = TOP
        for entry in self.pages[self.page].entries:
            draw_caps(surface, entry.keys, (16, y - 1), ">" if entry.sequence else "+")
            font.draw(surface, entry.name, (NAME_X, y), WHITE)
            y += 11
            if entry.info:
                y = draw_wrapped(surface, entry.info, (NAME_X, y), width - NAME_X - 16)
            y += ENTRY_GAP
        note = self.pages[self.page].note
        if note:
            draw_wrapped(surface, note, (16, y + 2), width - 32, GOLD)
        draw_hints(surface, self.hints, (width // 2, height - 16))
