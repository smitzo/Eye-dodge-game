from eye_dodge.input_state import InputState
from eye_dodge.models import Vec2
from eye_dodge.registry import create_mode, mode_infos


def test_registry_exposes_five_modes():
    infos = mode_infos()
    assert len(infos) == 5
    assert {info.key for info in infos} == {
        "classic_rain",
        "peripheral_sweep",
        "blink_gates",
        "focus_maze",
        "reflex_rings",
    }


def test_modes_update_without_pygame_display():
    for info in mode_infos():
        mode = create_mode(info.key)
        state = InputState(target=Vec2(560, 360), move=Vec2(0, 0))
        mode.update(1.0, state)
        assert mode.score.score > 0
        assert mode.score.level >= 1
