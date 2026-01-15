"""Mode registry."""

from __future__ import annotations

from collections.abc import Callable

from .difficulty import MODE_INFOS, ModeInfo
from .modes.base import BaseMode
from .modes.blink_gates import BlinkGatesMode
from .modes.classic_rain import ClassicRainMode
from .modes.focus_maze import FocusMazeMode
from .modes.peripheral_sweep import PeripheralSweepMode
from .modes.reflex_rings import ReflexRingsMode
from .settings import MODES


MODE_FACTORIES: dict[str, Callable[[], BaseMode]] = {
    "classic_rain": ClassicRainMode,
    "peripheral_sweep": PeripheralSweepMode,
    "blink_gates": BlinkGatesMode,
    "focus_maze": FocusMazeMode,
    "reflex_rings": ReflexRingsMode,
}


def mode_infos() -> list[ModeInfo]:
    return [MODE_INFOS[key] for key in MODES]


def create_mode(key: str) -> BaseMode:
    return MODE_FACTORIES[key]()
