"""Shared settings for Eye Dodge Arcade."""

from __future__ import annotations

from dataclasses import dataclass


TITLE = "Eye Dodge Arcade"
WIDTH = 1120
HEIGHT = 720
FPS = 60
PLAYER_RADIUS = 18
SAVE_DIR_NAME = ".eye-dodge"
SCORES_FILE = "scores.json"


@dataclass(frozen=True)
class Palette:
    ink: tuple[int, int, int] = (14, 18, 28)
    panel: tuple[int, int, int] = (28, 34, 48)
    panel_light: tuple[int, int, int] = (42, 51, 70)
    text: tuple[int, int, int] = (236, 241, 250)
    muted: tuple[int, int, int] = (148, 159, 177)
    cyan: tuple[int, int, int] = (73, 214, 230)
    lime: tuple[int, int, int] = (154, 230, 92)
    coral: tuple[int, int, int] = (247, 106, 111)
    gold: tuple[int, int, int] = (245, 190, 84)
    violet: tuple[int, int, int] = (158, 132, 255)
    white: tuple[int, int, int] = (255, 255, 255)
    black: tuple[int, int, int] = (0, 0, 0)


PALETTE = Palette()


MODES = [
    "classic_rain",
    "peripheral_sweep",
    "blink_gates",
    "focus_maze",
    "reflex_rings",
]
