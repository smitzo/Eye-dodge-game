"""Small gameplay data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import hypot


@dataclass(slots=True)
class Vec2:
    x: float
    y: float

    def copy(self) -> "Vec2":
        return Vec2(self.x, self.y)

    def clamp(self, min_x: float, min_y: float, max_x: float, max_y: float) -> None:
        self.x = max(min_x, min(max_x, self.x))
        self.y = max(min_y, min(max_y, self.y))

    def distance_to(self, other: "Vec2") -> float:
        return hypot(self.x - other.x, self.y - other.y)


@dataclass(slots=True)
class Player:
    pos: Vec2
    radius: float
    invulnerable_for: float = 0.0
    dash_cooldown: float = 0.0
    dash_flash: float = 0.0

    def tick(self, dt: float) -> None:
        self.invulnerable_for = max(0.0, self.invulnerable_for - dt)
        self.dash_cooldown = max(0.0, self.dash_cooldown - dt)
        self.dash_flash = max(0.0, self.dash_flash - dt)

    @property
    def can_dash(self) -> bool:
        return self.dash_cooldown <= 0.0

    @property
    def protected(self) -> bool:
        return self.invulnerable_for > 0.0


@dataclass(slots=True)
class Hazard:
    pos: Vec2
    radius: float
    vel: Vec2
    color: tuple[int, int, int]
    kind: str = "hazard"
    pulse: float = 0.0

    def update(self, dt: float) -> None:
        self.pos.x += self.vel.x * dt
        self.pos.y += self.vel.y * dt
        self.pulse += dt


@dataclass(slots=True)
class Collectible:
    pos: Vec2
    radius: float
    value: int
    color: tuple[int, int, int]
    pulse: float = 0.0

    def update(self, dt: float) -> None:
        self.pulse += dt


@dataclass(slots=True)
class ScoreState:
    score: int = 0
    level: int = 1
    lives: int = 3
    combo: int = 0
    elapsed: float = 0.0
    best_combo: int = 0
    events: list[str] = field(default_factory=list)

    def add_points(self, points: int, reason: str = "") -> None:
        self.score += max(0, points)
        if reason:
            self.events.append(reason)
            self.events = self.events[-4:]

    def add_combo(self, amount: int = 1) -> None:
        self.combo += amount
        self.best_combo = max(self.best_combo, self.combo)

    def break_combo(self) -> None:
        self.combo = 0

    def hit(self) -> None:
        self.lives -= 1
        self.break_combo()

    @property
    def over(self) -> bool:
        return self.lives <= 0
