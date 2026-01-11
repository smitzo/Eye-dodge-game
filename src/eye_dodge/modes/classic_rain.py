"""Classic falling-eye dodge mode."""

from __future__ import annotations

from ..models import Collectible, Hazard, Vec2
from ..settings import HEIGHT, PALETTE, WIDTH
from .base import BaseMode


class ClassicRainMode(BaseMode):
    key = "classic_rain"
    title = "Classic Rain"
    accent = PALETTE.cyan

    def _spawn(self, dt: float) -> None:
        self.spawn_timer -= dt
        if self.spawn_timer > 0:
            return
        difficulty = self.difficulty
        self.spawn_timer = max(0.13, difficulty.spawn_rate * self.rng.uniform(0.52, 0.92))
        speed = self.rng.uniform(185, 285) * difficulty.speed
        radius = self.rng.randint(18, 30)
        x = self.rng.randint(radius, WIDTH - radius)
        drift = self.rng.uniform(-42, 42) * difficulty.speed
        self.hazards.append(Hazard(Vec2(x, -radius), radius, Vec2(drift, speed), PALETTE.coral))
        if self.rng.random() < 0.23:
            self.collectibles.append(
                Collectible(
                    Vec2(self.rng.randint(60, WIDTH - 60), self.rng.randint(150, HEIGHT - 80)),
                    10,
                    140,
                    PALETTE.lime,
                )
            )
        self.message = "Rain pattern accelerating"
