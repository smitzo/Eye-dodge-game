"""Rotating ring reflex mode."""

from __future__ import annotations

import math

from ..models import Collectible, Hazard, Vec2
from ..settings import HEIGHT, PALETTE, WIDTH
from .base import BaseMode


class ReflexRingsMode(BaseMode):
    key = "reflex_rings"
    title = "Reflex Rings"
    accent = PALETTE.violet

    def _spawn(self, dt: float) -> None:
        self.spawn_timer -= dt
        if self.spawn_timer > 0:
            return
        difficulty = self.difficulty
        self.spawn_timer = max(0.26, difficulty.spawn_rate * 0.86)
        center = Vec2(WIDTH / 2, HEIGHT / 2 + 35)
        angle = self.time * (1.1 + difficulty.level * 0.08) + self.rng.uniform(-0.7, 0.7)
        radius_from_center = self.rng.uniform(170, 330)
        x = center.x + math.cos(angle) * radius_from_center
        y = center.y + math.sin(angle) * radius_from_center
        inward = Vec2((center.x - x) * 0.42 * difficulty.speed, (center.y - y) * 0.42 * difficulty.speed)
        self.hazards.append(Hazard(Vec2(x, y), self.rng.randint(16, 25), inward, PALETTE.violet, "ring"))
        if self.rng.random() < 0.2:
            token_angle = angle + math.pi / 2
            self.collectibles.append(
                Collectible(
                    Vec2(center.x + math.cos(token_angle) * 115, center.y + math.sin(token_angle) * 115),
                    9,
                    155,
                    PALETTE.cyan,
                )
            )
        self.message = "Ring pressure closing in"
