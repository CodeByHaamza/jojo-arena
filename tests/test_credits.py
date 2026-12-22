"""The credits screen: who made the game, whose JoJo is, and where the sounds of the
player's own pack come from (the pack says it in its credits.toml)."""

from jojo_arena.ui import text
from jojo_arena.ui.credits_scene import credit_lines
from jojo_arena.ui.sound_pack import pack_credits


def _text(lines) -> str:
    return "\n".join(row for row, _ in lines)


def test_without_a_pack_everything_is_the_game_s_own(tmp_path):
    assert pack_credits(tmp_path / "sound_pack") is None
    page = _text(credit_lines(None))
    assert "non affilié" in page and "MIT" in page
    assert text.CREDITS_NO_PACK.split()[0] in page


def test_a_pack_that_does_not_say_is_still_not_the_game_s(tmp_path):
    pack = tmp_path / "sound_pack"
    (pack / "music").mkdir(parents=True)
    (pack / "music" / "menu.ogg").write_bytes(b"")
    assert pack_credits(pack) == []
    assert "credits.toml" in _text(credit_lines([]))


def test_a_pack_names_its_sources_and_their_owners(tmp_path):
    pack = tmp_path / "sound_pack"
    pack.mkdir()
    (pack / "credits.toml").write_text(
        """
[[sources]]
what = "Les voix des persos"
what_en = "The fighters' voices"
source = "JoJo's Bizarre Adventure: All-Star Battle R, la copie du joueur"
rights = "Bandai Namco Entertainment, CyberConnect2"

[[sources]]
source = "a group without a name is left out"
""",
        encoding="utf-8",
    )
    sources = pack_credits(pack)
    assert len(sources) == 1
    page = _text(credit_lines(sources))
    assert "Les voix des persos" in page
    assert "All-Star Battle R" in page and "Bandai Namco" in page


def test_a_broken_credits_file_does_not_stop_the_game(tmp_path):
    pack = tmp_path / "sound_pack"
    pack.mkdir()
    (pack / "credits.toml").write_text("[[sources]\nwhat = ", encoding="utf-8")
    assert pack_credits(pack) == []
