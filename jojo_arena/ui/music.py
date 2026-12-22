"""The game's music: one original chiptune loop per screen family, rendered in code.

A player's sound pack can bring more (never the game itself): the music of an arena, a
theme for each fighter (`theme_<id>`: the one All-Star Battle R gives them, or Eyes of
Heaven's when they are not in it), the anime's theme for them (`anime_<id>`), and the
music under "To Be Continued" (`tbc`). Who plays decides what is heard: the hovered
fighter's theme on the select screen, and in a fight the themes of the two fighters in
turn, round by round (or the arena's, as the player prefers)."""

from __future__ import annotations

from jojo_arena.engine import music
from jojo_arena.engine.music import Track

NATURAL_MINOR = (0, 2, 3, 5, 7, 8, 10)
HARMONIC_MINOR = (0, 2, 3, 5, 7, 8, 11)
PHRYGIAN_DOMINANT = (0, 1, 4, 5, 7, 8, 10)

TRACKS = {
    # Menus: an upbeat minor riff.
    "menu": Track(
        tempo=138,
        root=57,  # A
        scale=NATURAL_MINOR,
        progression=(0, 5, 2, 6),
        motif=((0, 0, 3), (3, 2, 1), (4, 4, 2), (6, 2, 2), (8, 7, 4), (12, 4, 2), (14, 2, 2)),
    ),
    # Cairo at night: Middle-Eastern colors, a winding lead.
    "cairo_night": Track(
        tempo=126,
        root=50,  # D
        scale=PHRYGIAN_DOMINANT,
        progression=(0, 0, 1, 0),
        motif=(
            (0, 0, 2),
            (2, 1, 2),
            (4, 2, 2),
            (6, 1, 2),
            (8, 0, 4),
            (12, 4, 1),
            (13, 3, 1),
            (14, 2, 2),
        ),
    ),
    # The Joestar mansion: a gothic organ over harmonic minor.
    "joestar_mansion": Track(
        tempo=108,
        root=52,  # E
        scale=HARMONIC_MINOR,
        progression=(0, 5, 3, 4),
        motif=((0, 4, 4), (4, 3, 2), (6, 2, 2), (8, 6, 6), (14, 7, 2)),
        lead_wave="organ",
    ),
    # DIO's mansion: slow, low, a heartbeat of a bass under a chromatic organ line.
    "dio_mansion": Track(
        tempo=92,
        root=45,  # A
        scale=PHRYGIAN_DOMINANT,
        progression=(0, 1, 0, 5),
        motif=((0, 4, 3), (4, 5, 1), (5, 4, 3), (8, 1, 6), (14, 0, 2)),
        lead_wave="organ",
    ),
    # The bridge at the end of the journey: the same mode as the mansion, faster, lower.
    # A dream that is a nightmare: a fairground waltz gone wrong.
    "death13_dream": Track(
        tempo=84,
        root=50,  # D
        scale=PHRYGIAN_DOMINANT,
        progression=(0, 0, 1, 5),
        motif=((0, 7, 2), (2, 6, 2), (4, 4, 4), (8, 2, 2), (10, 1, 2), (12, 0, 4)),
        lead_wave="organ",
    ),
    # Above the city at night: the bridge's mode, a little slower, higher.
    "cairo_rooftops": Track(
        tempo=104,
        root=47,  # B
        scale=PHRYGIAN_DOMINANT,
        progression=(0, 1, 5, 1),
        motif=((0, 4, 2), (2, 5, 2), (4, 2, 4), (8, 4, 2), (10, 1, 4)),
        lead_wave="organ",
    ),
    "cairo_bridge": Track(
        tempo=118,
        root=43,  # G
        scale=PHRYGIAN_DOMINANT,
        progression=(0, 5, 1, 0),
        motif=((0, 2, 4), (2, 3, 2), (4, 4, 4), (6, 1, 2), (8, 0, 6), (14, 5, 2)),
        lead_wave="organ",
    ),
}


FIGHT_MUSIC = ("asbr", "anime", "stage")  # what a fight plays first (a setting)
TBC = "tbc"  # under the "To Be Continued" freeze (Roundabout, in the anime)


def theme_names(fighter_id: str) -> tuple[str, str]:
    """The two themes a pack can give a fighter: the game's, then the anime's."""
    return f"theme_{fighter_id}", f"anime_{fighter_id}"


def fighter_theme(fighter_id: str, prefer: str = "asbr") -> str | None:
    """That fighter's theme, the preferred kind first, if the pack has either."""
    game, anime = theme_names(fighter_id)
    order = (anime, game) if prefer == "anime" else (game, anime)
    return next((name for name in order if music.has(name)), None)


def fight_track(fighter_ids, round_number: int, stage_id: str, prefer: str = "asbr") -> str:
    """The music of a round: one fighter's theme, the other's the next round (player 1
    first), or the arena's when neither has one or the player prefers it."""
    if prefer != "stage":
        first = (round_number - 1) % 2
        for index in (first, 1 - first):
            theme = fighter_theme(fighter_ids[index], prefer)
            if theme is not None:
                return theme
    return track_for_stage(stage_id)


def track_for_stage(stage_id: str) -> str:
    """The music of an arena (the menu theme when it has none of its own): a rendered
    track, or one the player's sound pack brings for that arena."""
    return stage_id if stage_id in TRACKS or music.has(stage_id) else "menu"
