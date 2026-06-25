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
    character: str = "red"
    damage_scale: float = 1.0
    active: bool = True
    age: float = 0.0
    power_used: bool = False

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
    angle: float = 0.0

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
    structure: str
    spread: float


@dataclass(slots=True)
class Level:
    spec: LevelSpec
    blocks: list[Block]
    targets: list[Target]

    @property
    def cleared(self) -> bool:
        return all(not target.alive for target in self.targets)


@dataclass(frozen=True, slots=True)
class BirdCharacter:
    key: str
    name: str
    color: tuple[int, int, int]
    radius: float
    power: str
    description: str
    damage_scale: float = 1.0


BIRDS = (
    BirdCharacter("red", "Red", (225, 69, 58), 17, "steady", "Balanced impact bird"),
    BirdCharacter("blue", "Blue", (75, 149, 232), 13, "split", "Splits into three small birds"),
    BirdCharacter("bomb", "Bomb", (48, 50, 58), 19, "blast", "Explodes around the impact zone", 1.15),
    BirdCharacter("dash", "Dash", (246, 194, 67), 15, "dash", "Surges forward in flight", 0.9),
    BirdCharacter("tank", "Tank", (135, 91, 60), 22, "heavy", "Heavy wall breaker", 1.45),
)

BIRD_BY_KEY = {bird.key: bird for bird in BIRDS}


def level_spec(level: int) -> LevelSpec:
    level = max(1, level)
    rng = random.Random(level * 997)
    structures = ("tower", "pyramid", "bridge", "stair", "castle", "scatter")
    return LevelSpec(
        level=level,
        shots=max(4, 8 - min(3, level // 5)),
        gravity=610 + min(260, level * 7),
        wind=rng.uniform(-20, 20) * min(8.0, 0.8 + level * 0.16),
        block_health=52 + level * 9,
        target_count=min(16, 2 + level // 2),
        score_bonus=1000 + level * 260,
        structure=structures[(level - 1) % len(structures)],
        spread=min(230, 70 + level * 8),
    )


def build_level(level: int) -> Level:
    spec = level_spec(level)
    rng = random.Random(level * 3121)
    blocks: list[Block] = []
    targets: list[Target] = []
    start_x = 650 - min(120, level * 5)
    columns = min(9, 3 + level // 2)
    floors = min(7, 2 + level // 3)
    block_w = 54
    block_h = 32

    slots = _structure_slots(spec.structure, columns, floors)
    for column, floor, wide in slots:
        x = start_x + column * (block_w + 20)
        y = GROUND_Y - block_h * (floor + 1)
        material = _material_for(level, column, floor)
        width = 82 if wide else block_w
        height = 24 if wide else block_h
        health = spec.block_health * _material_scale(material)
        angle = rng.uniform(-4, 4) if spec.structure in {"scatter", "stair"} else 0.0
        blocks.append(Block(x, y, width, height, health, material, angle))

    if spec.structure in {"bridge", "castle"}:
        cap_y = GROUND_Y - block_h * (floors + 1)
        for column in range(max(1, columns - 1)):
            material = "ice" if (column + level) % 3 == 0 else "wood"
            blocks.append(Block(start_x + column * 74 + 35, cap_y, 86, 22, spec.block_health * _material_scale(material), material))

    open_slots = [(column, floor) for column, floor, _ in slots]
    rng.shuffle(open_slots)
    for index, (column, floor) in enumerate(open_slots[: min(spec.target_count, len(open_slots))]):
        x = start_x + column * 74 + block_w / 2
        y = GROUND_Y - block_h * (floor + 1) - 24
        targets.append(Target(Vec2(x, y), 17 + min(7, level // 5), 55 + level * 6 + index * 5))

    return Level(spec=spec, blocks=blocks, targets=targets)


def collide_projectile_with_block(projectile: Projectile, block: Block) -> bool:
    closest_x = max(block.x, min(projectile.pos.x, block.x + block.w))
    closest_y = max(block.y, min(projectile.pos.y, block.y + block.h))
    dx = projectile.pos.x - closest_x
    dy = projectile.pos.y - closest_y
    if dx * dx + dy * dy > projectile.radius * projectile.radius:
        return False
    impact = projectile.vel.length()
    block.damage(max(18, impact * 0.075 * projectile.damage_scale))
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
    target.damage(max(35, projectile.vel.length() * 0.11 * projectile.damage_scale))
    projectile.vel.x *= 0.62
    projectile.vel.y *= 0.62
    return True


def bird_for_shot(level: int, shot_index: int) -> BirdCharacter:
    unlocked = min(len(BIRDS), 2 + max(0, level - 1) // 2)
    return BIRDS[(level + shot_index - 1) % unlocked]


def bird_lineup(level: int, shots: int) -> list[BirdCharacter]:
    return [bird_for_shot(level, index) for index in range(shots)]


def split_projectile(projectile: Projectile) -> list[Projectile]:
    if projectile.power_used:
        return []
    projectile.power_used = True
    projectile.active = False
    return [
        Projectile(projectile.pos, Vec2(projectile.vel.x, projectile.vel.y - 95), 11, "blue", 0.75),
        Projectile(projectile.pos, Vec2(projectile.vel.x * 1.08, projectile.vel.y), 11, "blue", 0.75),
        Projectile(projectile.pos, Vec2(projectile.vel.x, projectile.vel.y + 95), 11, "blue", 0.75),
    ]


def dash_projectile(projectile: Projectile) -> None:
    if projectile.power_used:
        return
    projectile.power_used = True
    direction = projectile.vel.normalized()
    projectile.vel = projectile.vel + direction * 330


def blast_damage(center: Vec2, blocks: list[Block], targets: list[Target], radius: float, force: float) -> int:
    hits = 0
    for block in blocks:
        block_center = Vec2(block.x + block.w / 2, block.y + block.h / 2)
        distance = max(1.0, (block_center - center).length())
        if distance <= radius:
            block.damage(force * (1 - distance / radius))
            hits += 1
    for target in targets:
        distance = max(1.0, (target.pos - center).length())
        if distance <= radius:
            target.damage(force * 1.45 * (1 - distance / radius))
            hits += 1
    return hits


def _material_for(level: int, column: int, floor: int) -> str:
    if level >= 7 and (column * 2 + floor + level) % 5 == 0:
        return "steel"
    if level >= 4 and (column + floor) % 4 == 0:
        return "ice"
    return "stone" if (column + floor + level) % 3 == 0 else "wood"


def _material_scale(material: str) -> float:
    return {"wood": 1.0, "ice": 0.72, "stone": 1.28, "steel": 1.65}[material]


def _structure_slots(structure: str, columns: int, floors: int) -> list[tuple[int, int, bool]]:
    slots: list[tuple[int, int, bool]] = []
    center = (columns - 1) / 2
    for column in range(columns):
        if structure == "pyramid":
            height = max(1, floors - int(abs(column - center)))
        elif structure == "stair":
            height = max(1, min(floors, column + 1))
        elif structure == "bridge":
            height = floors if column in {0, columns - 1} else max(1, floors // 2)
        elif structure == "castle":
            height = floors if column % 2 == 0 else max(2, floors - 2)
        elif structure == "scatter":
            height = max(1, floors - (column % 3))
        else:
            height = floors
        for floor in range(height):
            wide = floor == height - 1 and structure in {"bridge", "castle", "tower"}
            slots.append((column, floor, wide))
    return slots
