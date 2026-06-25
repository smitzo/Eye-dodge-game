"""Pure physics and level generation for Fling Fortress."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from .settings import GROUND_Y, HEIGHT, WIDTH


@dataclass(slots=True)
class Vec2:
    x: float
    y: float

    def __add__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> "Vec2":
        return Vec2(self.x * scalar, self.y * scalar)

    def length(self) -> float:
        return math.hypot(self.x, self.y)

    def normalized(self) -> "Vec2":
        size = self.length()
        if size == 0:
            return Vec2(0, 0)
        return Vec2(self.x / size, self.y / size)

    def clamp_length(self, max_length: float) -> "Vec2":
        size = self.length()
        if size <= max_length:
            return Vec2(self.x, self.y)
        return self.normalized() * max_length


@dataclass(slots=True)
class Projectile:
    pos: Vec2
    vel: Vec2
    radius: float = 17
    active: bool = True
    age: float = 0.0

    def update(self, dt: float, gravity: float, wind: float) -> None:
        if not self.active:
            return
        self.vel.x += wind * dt
        self.vel.y += gravity * dt
        self.pos.x += self.vel.x * dt
        self.pos.y += self.vel.y * dt
        self.age += dt
        if self.pos.y + self.radius >= GROUND_Y:
            self.pos.y = GROUND_Y - self.radius
            self.vel.y *= -0.32
            self.vel.x *= 0.72
            if abs(self.vel.y) < 80 and abs(self.vel.x) < 80:
                self.active = False
        if self.pos.x < -120 or self.pos.x > WIDTH + 160 or self.pos.y > HEIGHT + 120 or self.age > 8:
            self.active = False


@dataclass(slots=True)
class Block:
    x: float
    y: float
    w: float
    h: float
    health: float
    material: str

    @property
    def alive(self) -> bool:
        return self.health > 0

    def damage(self, amount: float) -> None:
        self.health -= amount


@dataclass(slots=True)
class Target:
    pos: Vec2
    radius: float
    health: float

    @property
    def alive(self) -> bool:
        return self.health > 0

    def damage(self, amount: float) -> None:
        self.health -= amount


@dataclass(frozen=True, slots=True)
class LevelSpec:
    level: int
    shots: int
    gravity: float
    wind: float
    block_health: float
    target_count: int
    score_bonus: int


@dataclass(slots=True)
class Level:
    spec: LevelSpec
    blocks: list[Block]
    targets: list[Target]

    @property
    def cleared(self) -> bool:
        return all(not target.alive for target in self.targets)


def level_spec(level: int) -> LevelSpec:
    level = max(1, level)
    rng = random.Random(level * 997)
    return LevelSpec(
        level=level,
        shots=max(3, 7 - level // 3),
        gravity=610 + min(180, level * 8),
        wind=rng.uniform(-18, 18) * min(4.5, 0.8 + level * 0.18),
        block_health=55 + level * 8,
        target_count=min(8, 2 + level // 2),
        score_bonus=1000 + level * 220,
    )


def build_level(level: int) -> Level:
    spec = level_spec(level)
    rng = random.Random(level * 3121)
    blocks: list[Block] = []
    targets: list[Target] = []
    start_x = 690 - min(120, level * 7)
    columns = min(6, 2 + level // 2)
    floors = min(5, 2 + level // 3)
    block_w = 54
    block_h = 32

    for column in range(columns):
        x = start_x + column * 74
        for floor in range(floors):
            y = GROUND_Y - block_h * (floor + 1)
            material = "stone" if (column + floor + level) % 3 == 0 else "wood"
            health = spec.block_health * (1.25 if material == "stone" else 1.0)
            blocks.append(Block(x, y, block_w, block_h, health, material))
        if column < columns - 1:
            bridge_y = GROUND_Y - block_h * (floors + 1)
            blocks.append(Block(x + 42, bridge_y, 70, 24, spec.block_health * 0.9, "wood"))

    open_slots = [(column, floor) for column in range(columns) for floor in range(floors)]
    rng.shuffle(open_slots)
    for index, (column, floor) in enumerate(open_slots[: spec.target_count]):
        x = start_x + column * 74 + block_w / 2
        y = GROUND_Y - block_h * (floor + 1) - 21
        targets.append(Target(Vec2(x, y), 18 + min(5, level // 4), 55 + level * 5 + index * 4))

    return Level(spec=spec, blocks=blocks, targets=targets)


def collide_projectile_with_block(projectile: Projectile, block: Block) -> bool:
    closest_x = max(block.x, min(projectile.pos.x, block.x + block.w))
    closest_y = max(block.y, min(projectile.pos.y, block.y + block.h))
    dx = projectile.pos.x - closest_x
    dy = projectile.pos.y - closest_y
    if dx * dx + dy * dy > projectile.radius * projectile.radius:
        return False
    impact = projectile.vel.length()
    block.damage(max(18, impact * 0.075))
    if abs(dx) > abs(dy):
        projectile.vel.x *= -0.45
    else:
        projectile.vel.y *= -0.45
    projectile.vel.x *= 0.74
    projectile.vel.y *= 0.74
    return True


def collide_projectile_with_target(projectile: Projectile, target: Target) -> bool:
    delta = projectile.pos - target.pos
    if delta.length() > projectile.radius + target.radius:
        return False
    target.damage(max(35, projectile.vel.length() * 0.11))
    projectile.vel.x *= 0.62
    projectile.vel.y *= 0.62
    return True
