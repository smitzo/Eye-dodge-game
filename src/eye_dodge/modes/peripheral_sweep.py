"""Side scanner dodge mode."""

from __future__ import annotations

import math

from ..models import Collectible, Hazard, Vec2
from ..settings import HEIGHT, PALETTE, WIDTH
from .base import BaseMode


class PeripheralSweepMode(BaseMode):
    key = "peripheral_sweep"
    title = "Peripheral Sweep"
    accent = PALETTE.coral

    def _spawn(self, dt: float) -> None:
        self.spawn_timer -= dt
        if self.spawn_timer > 0:
            return
        difficulty = self.difficulty
        self.spawn_timer = max(0.18, difficulty.spawn_rate * 0.76)
        from_left = self.rng.random() < 0.5
        y = self.rng.randint(145, HEIGHT - 55)
        radius = self.rng.randint(16, 26)
        speed = self.rng.uniform(230, 345) * difficulty.speed
        wobble = math.sin(self.time * 1.4 + y) * 44
        x = -radius if from_left else WIDTH + radius
        vx = speed if from_left else -speed
        self.hazards.append(Hazard(Vec2(x, y), radius, Vec2(vx, wobble), PALETTE.coral, "laser"))
        if self.rng.random() < 0.28:
            self.collectibles.append(Collectible(Vec2(WIDTH / 2 + self.rng.uniform(-180, 180), y), 9, 150, PALETTE.gold))
        self.message = "Peripheral scanners crossing"
