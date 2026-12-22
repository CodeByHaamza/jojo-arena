"""Iggy and The Fool, Pet Shop and Horus: a dog and a falcon among the fighters. The sand
dome that nothing gets through, the DIO of sand, the glider; the ice spikes no guard
holds, the homing shards, the flight."""

from helpers import NONE, hold, kinds, make_duel, press, run, run_held, run_until

from jojo_arena.engine.actions import InputFrame


def test_the_sand_dome_stops_even_a_grab():
    match = make_duel("iggy", "dio_p3", p1=(150, 100), p2=(172, 100))
    iggy = match.fighters[0]
    match.step((press("heavy", move=(1.0, 0.0)), NONE))
    run(match, 3)
    run(match, 40, p2=press("heavy"))  # DIO's blood-sucking grab
    assert iggy.hp == iggy.max_hp


def test_a_dio_of_sand_rises_where_they_stand():
    match = make_duel("iggy", "mannequin_red", p1=(80, 100), p2=(220, 100))
    dummy = match.fighters[1]
    match.step((press("special", move=(1.0, 0.0)), NONE))
    run_until(match, lambda m: dummy.hp < dummy.max_hp, 60)


def test_the_glider_takes_him_where_he_aims():
    match = make_duel("iggy", "mannequin_red", p1=(80, 100), p2=(360, 30))
    iggy = match.fighters[0]
    match.step((press("stand"), NONE))
    run_until(match, lambda m: iggy.stance == "stand" and iggy.can_act(), 60)
    aim = InputFrame((0.0, 0.0), frozenset(), {"special": 1}, cursor=(200.0, 150.0))
    match.step((aim, NONE))
    run(match, 30)
    assert iggy.pos.x > 160 and iggy.pos.y > 120


def test_too_easy_answers_a_blow():
    match = make_duel("iggy", "jotaro_p3", p1=(150, 100), p2=(172, 100))
    iggy, jotaro = match.fighters
    match.step((press("stand"), NONE))
    run_until(match, lambda m: iggy.stance == "stand" and iggy.can_act(), 60)
    match.step((press("special", move=(1.0, 0.0)), NONE))
    run_until(match, lambda m: iggy.countering, 30)
    events = run(match, 30, p2=press("light"))
    assert "counter" in kinds(events) and jotaro.hp < jotaro.max_hp


def test_serves_you_right_goes_into_its_cutscene():
    match = make_duel("iggy", "mannequin_red", p1=(100, 100), p2=(160, 100))
    iggy = match.fighters[0]
    iggy.hh = match.rules.hh_max
    events = run(match, 60, p1=press("heart_heat", move=(1.0, 0.0)))
    assert match.cutscene is not None and match.cutscene.name == "sand_wave"
    assert "cutscene_start" in kinds(events)


def test_screech_brings_spikes_up_through_a_guard():
    match = make_duel("pet_shop", "mannequin_red", p1=(80, 100), p2=(200, 100))
    dummy = match.fighters[1]
    match.step((press("heavy"), hold("guard")))
    run_held(match, 50, p2=hold("guard"))
    assert dummy.hp < dummy.max_hp


def test_six_shards_of_ice():
    match = make_duel("pet_shop", "mannequin_red", p1=(80, 100), p2=(300, 100))
    run(match, 16, p1=press("special"))
    assert len(match.projectiles) == 6


def test_in_flight_he_goes_faster():
    match = make_duel("pet_shop", "mannequin_red")
    pet_shop = match.fighters[0]
    perched = pet_shop.walk_speed()
    match.step((press("stand"), NONE))
    run_until(match, lambda m: pet_shop.stance == "flight" and pet_shop.can_act(), 60)
    assert pet_shop.walk_speed() > perched


def test_cawww_freezes_them():
    match = make_duel("pet_shop", "mannequin_red", p1=(80, 100), p2=(200, 100))
    pet_shop, dummy = match.fighters
    pet_shop.hh = match.rules.hh_bar
    events = run(match, 60, p1=press("heart_heat"))
    assert "freeze" in kinds(events) and dummy.hp < dummy.max_hp


def test_skraaaaaw_goes_into_its_cutscene():
    match = make_duel("pet_shop", "mannequin_red", p1=(100, 100), p2=(200, 100))
    pet_shop = match.fighters[0]
    pet_shop.hh = match.rules.hh_max
    events = run(match, 60, p1=press("heart_heat", move=(1.0, 0.0)))
    assert match.cutscene is not None and match.cutscene.name == "horus_ice"
    assert "cutscene_start" in kinds(events)
