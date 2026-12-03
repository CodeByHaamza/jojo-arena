"""The awakenings of the end of Stardust Crusaders: Jotaro finds he can stop time longer,
DIO drinks a Joestar's blood and stops it for nine seconds (JoJo Wiki, The World: "a
maximum of nine seconds towards the end of Stardust Crusaders"; Dio Brando/History: "DIO
sucks Joseph's blood [...] Now DIO is able to stop time for nine seconds")."""

from helpers import make_duel, press, run

from jojo_arena.combat.kit import AwakeningDef, seconds_to_frames


def awaken(match, fighter):
    fighter.hh = fighter.kit.awakening.hh_cost
    fighter.stopped_seen_f = fighter.kit.awakening.needs_stopped_time_f  # seen enough of it
    return run(match, fighter.kit.awakening.charge_f + 4, p1=press("power_up"))


def test_an_awakening_with_no_stance_keeps_the_fighter_as_it_was():
    match = make_duel("jotaro_p3", "mannequin_red", p1=(150, 100), p2=(260, 100))
    jotaro = match.fighters[0]
    stance = jotaro.stance
    events = awaken(match, jotaro)
    assert any(e.kind == "awaken" for e in events)
    assert jotaro.awakened and jotaro.stance == stance


def test_awakened_jotaro_stops_time_a_second_longer():
    jotaro_kit = make_duel("jotaro_p3", "mannequin_red").fighters[0].kit
    assert jotaro_kit.awakening.time_stop_bonus_f == seconds_to_frames(1.0)
    stop = jotaro_kit.move("stand", "special").time_stop_f

    def stopped_for(awakened: bool) -> int:
        match = make_duel("jotaro_p3", "mannequin_red", p1=(150, 100), p2=(260, 100))
        jotaro = match.fighters[0]
        jotaro.awakened = awakened
        run(match, 20, p1=press("stand"))
        run(match, 1, p1=press("special"))
        run(match, 40)
        assert match.time_stop is not None
        return match.time_stop.frames_left + 40

    assert stopped_for(True) - stopped_for(False) == seconds_to_frames(1.0)
    assert stop > 0


def test_dio_cannot_awaken_before_he_has_drunk_a_joestar():
    match = make_duel("dio_p3", "mannequin_red", p1=(150, 100), p2=(260, 100))
    dio = match.fighters[0]
    awaken(match, dio)
    assert not dio.awakened  # no Joestar blood, no awakening
    assert not dio.can_awaken


def test_after_draining_joseph_dio_awakens_and_stops_time_for_nine_seconds():
    match = make_duel("dio_p3", "joseph_p3", p1=(150, 100), p2=(166, 100))
    dio = match.fighters[0]
    run(match, 60, p1=press("heavy"))  # the blood-sucking grab, at point-blank
    assert "joestar" in dio.fed_on
    events = awaken(match, dio)
    assert dio.awakened and any(e.kind == "awaken" for e in events)
    base = dio.kit.move("stand", "special").time_stop_f
    assert base + dio.kit.awakening.time_stop_bonus_f == seconds_to_frames(9.0)


def test_awakened_dio_closes_his_wounds():
    match = make_duel("dio_p3", "mannequin_red", p1=(150, 100), p2=(300, 100))
    dio = match.fighters[0]
    dio.awakened = True
    dio.blood = 0  # no blood left to heal with: only the awakening heals him
    dio.hp = dio.max_hp - 200
    before = dio.hp
    run(match, 120)
    assert dio.hp > before


def test_an_awakening_without_a_stance_or_an_effect_is_refused():
    import pytest

    with pytest.raises(ValueError):
        AwakeningDef.from_data({"bars": 1}, 100.0)


def test_jotaro_awakens_only_after_being_caught_in_stopped_time():
    match = make_duel("jotaro_p3", "dio_p3", p1=(150, 100), p2=(260, 100))
    jotaro, dio = match.fighters
    awakening = jotaro.kit.awakening
    assert awakening.needs_stopped_time_f > 0
    jotaro.hh = awakening.hh_cost
    assert not jotaro.can_awaken and jotaro.awakening_progress == 0
    run(match, 20, p2=press("stand"))
    run(match, 1, p2=press("special"))  # ZA WARUDO
    run(match, awakening.needs_stopped_time_f + 60)  # its startup, then the stop itself
    assert jotaro.awakening_progress == 1.0
    jotaro.hh = awakening.hh_cost
    assert jotaro.can_awaken  # he has seen it: the same power in himself
