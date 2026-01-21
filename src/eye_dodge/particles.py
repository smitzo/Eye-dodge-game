"""Tiny particle system for arcade feedback."""

from __future__ import annotations

import random
from dataclasses import dataclass

import pygame

from .models import Vec2


@dataclass(slots=True)
class Particle:
    pos: Vec2
    vel: Vec2
    color: tuple[int, int, int]
    ttl: float
    radius: float

    def update(self, dt: float) -> None:
        self.pos.x += self.vel.x * dt
        self.pos.y += self.vel.y * dt
        self.ttl -= dt
        self.radius = max(0.0, self.radius - dt * 9)


class ParticleBurst:
    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.items: list[Particle] = []

    def burst(self, pos: Vec2, color: tuple[int, int, int], count: int = 12, speed: float = 170) -> None:
        for _ in range(count):
            self.items.append(
                Particle(
                    pos.copy(),
                    Vec2(self.rng.uniform(-speed, speed), self.rng.uniform(-speed, speed)),
                    color,
                    self.rng.uniform(0.25, 0.55),
                    self.rng.uniform(3, 7),
                )
            )

    def update(self, dt: float) -> None:
        for item in self.items:
            item.update(dt)
        self.items = [item for item in self.items if item.ttl > 0 and item.radius > 0]

    def draw(self, surface: pygame.Surface) -> None:
        for item in self.items:
            alpha = max(0, min(255, int(255 * item.ttl * 2)))
            color = (*item.color, alpha)
            layer = pygame.Surface((int(item.radius * 3), int(item.radius * 3)), pygame.SRCALPHA)
            pygame.draw.circle(layer, color, layer.get_rect().center, int(item.radius))
            surface.blit(layer, (item.pos.x - item.radius, item.pos.y - item.radius))
