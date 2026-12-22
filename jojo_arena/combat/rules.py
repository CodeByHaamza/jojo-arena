"""Global fight rules, loaded from rules.toml and converted to per-frame units."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from jojo_arena.combat.status import StatusDef, load_statuses
from jojo_arena.engine.data import load_toml, seconds_to_frames

RULES_PATH = Path(__file__).with_name("rules.toml")
HZ = 60


def per_frame(px_per_s: float) -> float:
    return px_per_s / HZ


def per_frame_sq(px_per_s2: float) -> float:
    return px_per_s2 / (HZ * HZ)


@dataclass(frozen=True)
class Rules:
    body_radius: float
    hurt_radius: float
    walk_speed: float  # px/frame
    knockback_friction: float  # px/frame²
    obstacle_damage_per_speed: float  # per px/s
    wall_bounce_min_speed: float  # px/frame
    wall_bounce_keep: float
    wall_bounce_stun_f: int
    wall_bounce_damage: int
    guard_damage_reduction: float
    guard_gauge_max: float
    guard_gauge_per_damage: float
    guard_regen_delay_f: int
    guard_regen_per_f: float
    guard_break_stun_f: int
    blockstun_ratio: float
    block_pushback_ratio: float
    guard_arc_cos: float  # cosine of half the guarded arc
    dash_duration_f: int
    dash_speed: float  # px/frame
    dash_invincible_f: int
    dash_recovery_f: int
    dash_cancel_on_hit: bool
    stylish_window_f: int
    stylish_slowmo_f: int
    hh_bar: float
    hh_max: float
    hh_per_damage_dealt: float
    hh_per_damage_taken: float
    hh_block_ratio: float
    hh_stylish_gain: float
    hh_pose_per_f: float
    hha_cost: float
    gha_cost: float
    super_freeze_f: int
    flash_cancel_cost: float
    flash_cancel_freeze_f: int
    resolve_threshold: float
    resolve_damage_bonus: float
    stance_switch_f: int
    clash_window_f: int
    clash_duration_f: int
    clash_loser_damage: int
    clash_loser_knockback: float  # px/frame
    clash_loser_hitstun_f: int
    clash_tie_knockback: float  # px/frame
    clash_spacing: float
    round_timer_f: int
    round_intro_f: int
    round_outro_f: int
    ko_slowmo_f: int
    tbc_hold_f: int  # a fight won in style: the frozen "To Be Continued" picture
    sudden_death_hp: int
    carry_heart_heat: bool
    training_refill_f: int
    combo_full_moves: int
    combo_step: float
    combo_min_scale: float
    counter_freeze_f: int
    remote_hold_f: int
    remote_break_stun_f: int
    remote_body: float  # how big a Stand away is, to what it is weak to
    inside_tick_f: int  # a body inside another one eats it in bites this far apart
    struggle_f: int  # each button the host mashes shortens the stay this much
    hamon_struggle_mult: float  # the Ripple pushes the intruder out this much faster
    hamon_expel_damage: int  # and burns it on the way out
    expel_stun_f: int  # the host staggers when the body comes out of it
    throw_reach: float
    carry_speed_mult: float
    throw_speed: float  # px/frame
    throw_radius: float
    throw_lifetime_f: int
    throw_hitstun_f: int
    erased_respawn_mult: float  # an erased prop comes back this much more slowly
    throw_knockback: float  # px/frame
    throw_hitstop_f: int
    prop_swing: dict  # the generic move that swings a carried prop
    strong_throw: float
    time_stop_damage_mult: float
    stand_hurt_radius: float
    stand_front: float
    stand_back: float
    stand_side: float
    time_stop_flash_f: int
    time_stop_resist_first_f: int
    time_stop_resist_growth_f: int
    time_stop_projectile_flight_f: int
    hamon_max: float
    hamon_start: float
    hamon_breath_per_f: float
    hamon_hold_f: int
    hamon_boost_mult: float
    hamon_weak_natures: tuple[str, ...]
    hamon_vs_weak_mult: float
    hamon_regen_block_f: int
    blood_max: float
    blood_start: float
    blood_per_drain: float
    vampire_regen_delay_f: int
    vampire_regen_per_f: float
    regen_blood_per_hp: float
    vampire_stance_min_blood: float
    vampire_stance_blood_per_f: float
    sun_undead_natures: tuple[str, ...]
    sun_blood_per_f: float
    sun_damage_per_f: float
    sun_hamon_mult: float
    sun_burn_ramp_f: int
    sun_burn_max_mult: float
    sun_burn_cool_per_f: int
    statuses: dict[str, StatusDef]  # fire, cold, a current: what a blow leaves behind
    status_tick_f: int

    @classmethod
    def from_data(cls, data: dict) -> Rules:
        body, knock, wall = data["body"], data["knockback"], data["wall_bounce"]
        guard, dash, hh, clash = data["guard"], data["dash"], data["heart_heat"], data["clash"]
        rnd, stand, stop = data["round"], data["stand"], data["time_stop"]
        return cls(
            gha_cost=hh["gha_cost"],
            stand_hurt_radius=stand["hurt_radius"],
            stand_front=stand["front"],
            stand_back=stand["back"],
            stand_side=stand["side"],
            time_stop_flash_f=seconds_to_frames(stop["flash_s"]),
            time_stop_resist_first_f=seconds_to_frames(stop["resist_first_s"]),
            time_stop_resist_growth_f=seconds_to_frames(stop["resist_growth_s"]),
            time_stop_projectile_flight_f=stop["projectile_flight_f"],
            hamon_max=data["hamon"]["max"],
            hamon_start=data["hamon"]["start"],
            hamon_breath_per_f=data["hamon"]["breath_per_s"] / HZ,
            hamon_hold_f=seconds_to_frames(data["hamon"]["hold_s"]),
            hamon_boost_mult=data["hamon"]["boost_mult"],
            hamon_weak_natures=tuple(data["hamon"]["weak_natures"]),
            hamon_vs_weak_mult=data["hamon"]["vs_weak_mult"],
            hamon_regen_block_f=seconds_to_frames(data["hamon"]["regen_block_s"]),
            blood_max=data["vampire"]["blood_max"],
            blood_start=data["vampire"]["blood_start"],
            blood_per_drain=data["vampire"]["blood_per_drain"],
            vampire_regen_delay_f=seconds_to_frames(data["vampire"]["regen_delay_s"]),
            vampire_regen_per_f=data["vampire"]["regen_per_s"] / HZ,
            regen_blood_per_hp=data["vampire"]["regen_blood_per_hp"],
            vampire_stance_min_blood=data["vampire"]["stance_min_blood"],
            vampire_stance_blood_per_f=data["vampire"]["stance_blood_per_s"] / HZ,
            sun_undead_natures=tuple(data["sun"]["undead_natures"]),
            sun_blood_per_f=data["sun"]["blood_per_s"] / HZ,
            sun_damage_per_f=data["sun"]["damage_per_s"] / HZ,
            sun_hamon_mult=data["sun"]["hamon_breath_mult"],
            sun_burn_ramp_f=seconds_to_frames(data["sun"]["burn_ramp_s"]),
            sun_burn_max_mult=data["sun"]["burn_max_mult"],
            sun_burn_cool_per_f=data["sun"]["burn_cool_per_f"],
            statuses=load_statuses(data["status"]),
            status_tick_f=data["status"]["tick_every_f"],
            round_timer_f=seconds_to_frames(rnd["timer_s"]),
            round_intro_f=seconds_to_frames(rnd["intro_s"]),
            round_outro_f=seconds_to_frames(rnd["outro_s"]),
            ko_slowmo_f=seconds_to_frames(rnd["ko_slowmo_s"]),
            tbc_hold_f=seconds_to_frames(rnd["tbc_hold_s"]),
            sudden_death_hp=rnd["sudden_death_hp"],
            carry_heart_heat=rnd["carry_heart_heat"],
            training_refill_f=seconds_to_frames(data["training"]["refill_after_s"]),
            combo_full_moves=data["combo"]["full_moves"],
            combo_step=data["combo"]["step"],
            combo_min_scale=data["combo"]["min_scale"],
            counter_freeze_f=data["counter"]["freeze_f"],
            remote_hold_f=seconds_to_frames(data["control"]["hold_s"]),
            throw_reach=data["throw"]["reach"],
            carry_speed_mult=data["throw"]["carry_speed_mult"],
            throw_speed=per_frame(data["throw"]["speed"]),
            throw_radius=data["throw"]["radius"],
            throw_lifetime_f=seconds_to_frames(data["throw"]["lifetime_s"]),
            throw_hitstun_f=data["throw"]["hitstun_f"],
            erased_respawn_mult=data["throw"].get("erased_respawn_mult", 1.0),
            throw_knockback=per_frame(data["throw"]["knockback"]),
            throw_hitstop_f=data["throw"]["hitstop_f"],
            prop_swing=dict(data["prop_swing"]),
            strong_throw=data["throw"]["strong_throw"],
            remote_break_stun_f=seconds_to_frames(data["control"]["break_stun_s"]),
            remote_body=data["control"].get("stand_body", 12),
            inside_tick_f=data["infiltration"]["tick_every_f"],
            struggle_f=data["infiltration"]["struggle_f"],
            hamon_struggle_mult=data["infiltration"]["hamon_struggle_mult"],
            hamon_expel_damage=data["infiltration"]["hamon_expel_damage"],
            expel_stun_f=data["infiltration"]["expel_stun_f"],
            time_stop_damage_mult=stop["damage_mult"],
            clash_window_f=clash["window_f"],
            clash_duration_f=seconds_to_frames(clash["duration_s"]),
            clash_loser_damage=clash["loser_damage"],
            clash_loser_knockback=per_frame(clash["loser_knockback"]),
            clash_loser_hitstun_f=clash["loser_hitstun_f"],
            clash_tie_knockback=per_frame(clash["tie_knockback"]),
            clash_spacing=clash["spacing"],
            hh_bar=hh["bar_size"],
            hh_max=hh["bar_size"] * hh["bars"],
            hh_per_damage_dealt=hh["gain_per_damage_dealt"],
            hh_per_damage_taken=hh["gain_per_damage_taken"],
            hh_block_ratio=hh["block_gain_ratio"],
            hh_stylish_gain=hh["stylish_gain"],
            hh_pose_per_f=hh["pose_gain_per_s"] / HZ,
            hha_cost=hh["hha_cost"],
            super_freeze_f=seconds_to_frames(hh["super_freeze_s"]),
            flash_cancel_cost=hh["flash_cancel_cost"],
            flash_cancel_freeze_f=hh["flash_cancel_freeze_f"],
            resolve_threshold=data["resolve"]["threshold"],
            resolve_damage_bonus=data["resolve"]["damage_bonus"],
            stance_switch_f=data["stance"]["switch_f"],
            body_radius=body["radius"],
            hurt_radius=body["hurt_radius"],
            walk_speed=per_frame(body["walk_speed"]),
            knockback_friction=per_frame_sq(knock["friction"]),
            obstacle_damage_per_speed=knock["obstacle_damage_per_speed"],
            wall_bounce_min_speed=per_frame(wall["min_speed"]),
            wall_bounce_keep=wall["keep"],
            wall_bounce_stun_f=wall["stun_f"],
            wall_bounce_damage=wall["damage"],
            guard_damage_reduction=guard["damage_reduction"],
            guard_gauge_max=guard["gauge_max"],
            guard_gauge_per_damage=guard["gauge_per_damage"],
            guard_regen_delay_f=seconds_to_frames(guard["regen_delay_s"]),
            guard_regen_per_f=guard["regen_per_s"] / HZ,
            guard_break_stun_f=seconds_to_frames(guard["break_stun_s"]),
            blockstun_ratio=guard["blockstun_ratio"],
            block_pushback_ratio=guard["pushback_ratio"],
            guard_arc_cos=math.cos(math.radians(guard["arc_deg"] / 2)),
            dash_duration_f=dash["duration_f"],
            dash_speed=per_frame(dash["speed"]),
            dash_invincible_f=dash["invincible_f"],
            dash_recovery_f=dash["recovery_f"],
            dash_cancel_on_hit=dash.get("cancel_on_hit", False),
            stylish_window_f=dash["stylish_window_f"],
            stylish_slowmo_f=seconds_to_frames(dash["stylish_slowmo_s"]),
        )


def load_rules(path: Path = RULES_PATH) -> Rules:
    return Rules.from_data(load_toml(path))
