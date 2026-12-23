"""Cutscenes of the Great Heat Attacks: the fight holds while one of these plays.

Each cutscene is a short script over its frame counter: where the camera looks (centre
and an integer zoom, so pixels stay square), who stands where in which pose, which words
pop and which effects burst. The world is drawn on its own surface, then the camera
crops and enlarges it without smoothing; shouts are written over it, in screen space.
The simulation only knows how long a cutscene lasts and what lands at its end.
"""

from __future__ import annotations

from jojo_arena.combat.cutscene import Cutscene
from jojo_arena.combat.match import Match
from jojo_arena.ui.cutscenes.base import SCREEN, CutscenePlayer
from jojo_arena.ui.cutscenes.egypt import (
    AnubisThrough,
    BastetCars,
    EmperorHangedMan,
    GebSpike,
    HorusIce,
    SandWave,
    VoidMiasma,
)
from jojo_arena.ui.cutscenes.part1 import (
    Absorption,
    EyeBarrage,
    HairDance,
    NeckBreaker,
    ScarfTrap,
    SunlightYellowOverdrive,
    TornadoOverdrive,
)
from jojo_arena.ui.cutscenes.part2 import (
    AtmosphericRift,
    BurnBlack,
    EsidisiTears,
    JoestarBlood,
    LightDeluge,
    OverdriveBeat,
    SelfDestruct,
    UltimateThing,
)
from jojo_arena.ui.cutscenes.part3 import (
    ChariotClones,
    CrossfireSpecial,
    HermitOverdrive,
    HierophantInside,
    HierophantWeb,
    RoadRoller,
    StarFinish,
    draw_road_roller,
)

CUTSCENES = {
    "hermit_overdrive": HermitOverdrive,
    "road_roller": RoadRoller,
    "star_finish": StarFinish,
    "chariot_clones": ChariotClones,
    "hierophant_web": HierophantWeb,
    "hierophant_inside": HierophantInside,
    "sunlight_yellow_overdrive": SunlightYellowOverdrive,
    "tornado_overdrive": TornadoOverdrive,
    "absorption": Absorption,
    "hair_dance": HairDance,
    "neck_breaker": NeckBreaker,
    "scarf_trap": ScarfTrap,
    "eye_barrage": EyeBarrage,
    "atmospheric_rift": AtmosphericRift,
    "esidisi_tears": EsidisiTears,
    "ultimate_thing": UltimateThing,
    "joestar_blood": JoestarBlood,
    "light_deluge": LightDeluge,
    "burn_black": BurnBlack,
    "overdrive_beat": OverdriveBeat,
    "self_destruct": SelfDestruct,
    "crossfire_special": CrossfireSpecial,
    "void_miasma": VoidMiasma,
    "emperor_hanged_man": EmperorHangedMan,
    "bastet_cars": BastetCars,
    "geb_spike": GebSpike,
    "anubis_through": AnubisThrough,
    "sand_wave": SandWave,
    "horus_ice": HorusIce,
}


def make_cutscene(view, match: Match, scene: Cutscene) -> CutscenePlayer:
    return CUTSCENES.get(scene.name, CutscenePlayer)(view, match, scene)


__all__ = ["CUTSCENES", "SCREEN", "CutscenePlayer", "draw_road_roller", "make_cutscene"]
