"""Difficulty and mode metadata."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Difficulty:
    level: int
    speed: float
    spawn_rate: float
    point_multiplier: float
    sensor_smoothing: float


@dataclass(frozen=True, slots=True)
class ModeInfo:
    key: str
    title: str
    tagline: str
    accent: tuple[int, int, int]
    goal: str


def level_from_score(score: int) -> int:
    return min(12, max(1, score // 900 + 1))


def difficulty_for(score: int) -> Difficulty:
    level = level_from_score(score)
    return Difficulty(
        level=level,
        speed=1.0 + (level - 1) * 0.11,
        spawn_rate=max(0.32, 0.92 - (level - 1) * 0.045),
        point_multiplier=1.0 + (level - 1) * 0.08,
        sensor_smoothing=max(0.08, 0.24 - (level - 1) * 0.01),
    )


MODE_INFOS = {
    "classic_rain": ModeInfo(
        key="classic_rain",
        title="Classic Rain",
        tagline="Dodge falling watcher eyes and build clean survival chains.",
        accent=(73, 214, 230),
        goal="Survive the rain and collect focus shards.",
    ),
    "peripheral_sweep": ModeInfo(
        key="peripheral_sweep",
        title="Peripheral Sweep",
        tagline="Read sweeping scanners before they box you in.",
        accent=(247, 106, 111),
        goal="Stay out of scanning lanes while grabbing lane bonuses.",
    ),
    "blink_gates": ModeInfo(
        key="blink_gates",
        title="Blink Gates",
        tagline="Dash through open pupils before they blink shut.",
        accent=(245, 190, 84),
        goal="Thread the gates and keep your timing streak alive.",
    ),
    "focus_maze": ModeInfo(
        key="focus_maze",
        title="Focus Maze",
        tagline="Flow through shifting corridors under pressure.",
        accent=(154, 230, 92),
        goal="Collect iris tokens and avoid closing walls.",
    ),
    "reflex_rings": ModeInfo(
        key="reflex_rings",
        title="Reflex Rings",
        tagline="Slip through rotating ring gaps with tiny corrections.",
        accent=(158, 132, 255),
        goal="Orbit, dodge, score, repeat.",
    ),
}
