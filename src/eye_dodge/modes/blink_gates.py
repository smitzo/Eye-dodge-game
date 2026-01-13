"""Blinking gate timing mode."""

from __future__ import annotations

from ..models import Collectible, Hazard, Vec2
from ..settings import HEIGHT, PALETTE, WIDTH
from .base import BaseMode


class BlinkGatesMode(BaseMode):
    key = "blink_gates"
    title = "Blink Gates"
    accent = PALETTE.gold

    def _spawn(self, dt: float) -> None:
        self.spawn_timer -= dt
        if self.spawn_timer > 0:
            return
        difficulty = self.difficulty
        self.spawn_timer = max(0.42, difficulty.spawn_rate * 1.18)
        gap_y = self.rng.randint(190, HEIGHT - 120)
        gate_x = self.rng.randint(140, WIDTH - 140)
        speed = self.rng.uniform(150, 220) * difficulty.speed
        for offset in (-92, 92):
            self.hazards.append(
                Hazard(
                    Vec2(gate_x + offset, -35),
                    34,
                    Vec2(self.rng.uniform(-20, 20), speed),
                    PALETTE.gold,
                    "laser",
                )
            )
        self.collectibles.append(Collectible(Vec2(gate_x, gap_y), 11, 175, PALETTE.cyan))
        self.message = "Gate gap marked by the shard"
