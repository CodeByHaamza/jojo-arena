"""The balance tool runs: bots fight a matchup and the table comes out."""

import balance


def test_a_bot_fight_ends_with_a_result():
    winner, dealt, taken = balance.fight("jotaro_p3", "kakyoin", seed=1)
    assert winner in (0, 1, None)
    assert dealt >= 0 and taken >= 0


def test_the_report_lists_every_fighter():
    table = balance.run(["jotaro_p3", "dio_p3"], fights=1)
    text = balance.report(table, ["jotaro_p3", "dio_p3"])
    assert "jotaro_p3" in text and "dio_p3" in text and "%" in text


def test_names_that_are_not_fighters_are_dropped():
    # The workflow passes every changed .toml under characters/: lines, looks, lore...
    names = ["lines", "kakyoin", "kakyoin", "star_platinum", "part3", "dio_p3"]
    assert balance.fighters_for(names) == ["kakyoin", "dio_p3"]
