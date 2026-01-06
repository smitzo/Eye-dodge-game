"""Unified player input state."""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from .models import Vec2


@dataclass(slots=True)
class SensorSnapshot:
    enabled: bool = False
    active: bool = False
    source: str = "off"
    gaze: Vec2 | None = None
    hand: Vec2 | None = None
    pinch: bool = False
    open_palm: bool = False
    message: str = "Sensors off"


@dataclass(slots=True)
class InputState:
    target: Vec2
    move: Vec2
    dash: bool = False
    confirm: bool = False
    pause: bool = False
    back: bool = False
    sensor: SensorSnapshot | None = None


def keyboard_vector(keys: pygame.key.ScancodeWrapper) -> Vec2:
    x = 0
    y = 0
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        x -= 1
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        x += 1
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        y -= 1
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        y += 1
    return Vec2(float(x), float(y))
