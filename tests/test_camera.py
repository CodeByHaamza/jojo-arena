"""The camera: framing, focus, follow, and the crisp pixel size it is drawn at."""

from jojo_arena.engine.camera import Camera, pixel_layout
from jojo_arena.engine.geometry import Vec2

W, H = 480, 270


def settle(camera: Camera, steps: int = 120) -> None:
    for _ in range(steps):
        camera.update()


def test_at_rest_it_shows_the_whole_picture():
    camera = Camera((W, H))
    settle(camera)
    assert camera.zoom == 1.0
    assert camera.center == Vec2(W / 2, H / 2)


def test_two_points_close_together_are_framed_closer_but_not_past_the_cap():
    camera = Camera((W, H))
    camera.frame([Vec2(200, 130), Vec2(240, 140)], margin=40, max_zoom=1.25)
    settle(camera)
    assert 1.0 < camera.zoom <= 1.25


def test_two_points_far_apart_keep_the_whole_picture():
    camera = Camera((W, H))
    camera.frame([Vec2(20, 30), Vec2(460, 250)], margin=40, max_zoom=1.25)
    settle(camera)
    assert camera.zoom == 1.0


def test_a_focus_wins_over_the_framing_then_lets_go():
    camera = Camera((W, H))
    camera.focus(Vec2(100, 80), zoom=2.0, frames=10)
    for _ in range(10):
        camera.frame([Vec2(30, 30), Vec2(450, 240)])
        camera.update()
    assert camera.zoom > 1.5
    for _ in range(120):
        camera.frame([Vec2(30, 30), Vec2(450, 240)])
        camera.update()
    assert camera.zoom < 1.05


def test_a_stronger_focus_is_not_overridden_by_a_weaker_one():
    camera = Camera((W, H))
    camera.focus(Vec2(100, 80), zoom=2.0, frames=30, priority=2)
    camera.focus(Vec2(400, 200), zoom=1.5, frames=30, priority=1)
    settle(camera, 20)
    assert camera.center.x < W / 2


def test_follow_lasts_only_while_it_is_asked_for():
    camera = Camera((W, H))
    for _ in range(40):
        camera.follow(Vec2(400, 60), zoom=1.75)
        camera.update()
    assert camera.center.x > W / 2 and camera.zoom > 1.5
    settle(camera)
    assert camera.zoom == 1.0


def test_the_view_never_leaves_the_picture():
    camera = Camera((W, H))
    for _ in range(60):
        camera.follow(Vec2(0, 0), zoom=2.0)
        camera.update()
    half_w, half_h = W / camera.zoom / 2, H / camera.zoom / 2
    assert camera.center.x >= half_w - 1e-6 and camera.center.y >= half_h - 1e-6


def test_disabled_it_stays_still():
    camera = Camera((W, H))
    camera.enabled = False
    camera.focus(Vec2(100, 80), zoom=2.0, frames=30)
    settle(camera, 20)
    assert camera.zoom == 1.0 and camera.center == Vec2(W / 2, H / 2)


def test_pixels_stay_whole_on_the_window():
    # At x4, a 1.3 zoom becomes 5 window pixels per art pixel: crisp, never 5.2.
    pixel, left, top, view_w, view_h = pixel_layout((W, H), 4, Vec2(240, 135), 1.3)
    assert pixel == 5
    assert view_w == W * 4 / 5 and view_h == H * 4 / 5
    assert left == 240 - view_w / 2 and top == 135 - view_h / 2


def test_the_layout_is_clamped_to_the_picture():
    pixel, left, top, view_w, view_h = pixel_layout((W, H), 4, Vec2(0, 0), 2.0)
    assert pixel == 8 and left == 0 and top == 0


def test_the_moving_camera_setting_is_kept_and_read_back():
    from jojo_arena.settings import Settings, parse_settings

    settings = Settings()
    assert settings.camera is True
    settings.camera = False
    assert parse_settings(settings.to_json()).camera is False
    assert parse_settings({"camera": "yes"}).camera is True  # wrong type: the default


def test_the_fight_view_frames_the_fighters_and_lets_go_during_a_cutscene():
    from jojo_arena.ui.fight_camera import FightCamera

    class F:
        def __init__(self, i, x, y):
            self.index, self.pos = i, Vec2(x, y)

    class M:
        super_user = None
        projectiles = []
        fighters = [F(0, 220, 130), F(1, 250, 135)]

    director = FightCamera((W, H))
    for _ in range(120):
        director.update(M(), lambda i: Vec2(0, -20), lambda f: False)
    assert director.camera.zoom > 1.0
    director.reset()
    assert director.camera.at_rest
