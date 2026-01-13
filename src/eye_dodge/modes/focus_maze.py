"""Shifting corridor mode."""

from __future__ import annotations

from ..models import Collectible, Hazard, Vec2
from ..settings import HEIGHT, PALETTE, WIDTH
from .base import BaseMode


class FocusMazeMode(BaseMode):
    key = "focus_maze"
    title = "Focus Maze"
    accent = PALETTE.lime

    def _spawn(self, dt: float) -> None:
        self.spawn_timer -= dt
        if self.spawn_timer > 0:
            return
        difficulty = self.difficulty
        self.spawn_timer = max(0.55, difficulty.spawn_rate * 1.38)
        gap_center = self.rng.randint(210, WIDTH - 210)
        speed = self.rng.uniform(145, 205) * difficulty.speed
        y = -25
        for x in range(70, WIDTH - 40, 72):
            if abs(x - gap_center) < 105:
                continue
            self.hazards.append(Hazard(Vec2(x, y), 24, Vec2(self.rng.uniform(-12, 12), speed), PALETTE.lime, "wall"))
        self.collectibles.append(
            Collectible(
                Vec2(gap_center + self.rng.uniform(-45, 45), self.rng.randint(180, HEIGHT - 120)),
                10,
                165,
                PALETTE.gold,
            )
        )
        self.message = "Find the breathing corridor"
