"""Pygame UI drawing helpers."""

from __future__ import annotations

import math
from dataclasses import dataclass

import pygame

from .settings import PALETTE


@dataclass(slots=True)
class Fonts:
    title: pygame.font.Font
    heading: pygame.font.Font
    body: pygame.font.Font
    small: pygame.font.Font

    @classmethod
    def load(cls) -> "Fonts":
        return cls(
            title=pygame.font.SysFont("arial", 58, bold=True),
            heading=pygame.font.SysFont("arial", 30, bold=True),
            body=pygame.font.SysFont("arial", 22),
            small=pygame.font.SysFont("arial", 16),
        )


def draw_text(surface: pygame.Surface, font: pygame.font.Font, text: str, pos: tuple[int, int], color=PALETTE.text) -> pygame.Rect:
    image = font.render(text, True, color)
    rect = image.get_rect(topleft=pos)
    surface.blit(image, rect)
    return rect


def draw_centered(surface: pygame.Surface, font: pygame.font.Font, text: str, center: tuple[int, int], color=PALETTE.text) -> pygame.Rect:
    image = font.render(text, True, color)
    rect = image.get_rect(center=center)
    surface.blit(image, rect)
    return rect


def draw_panel(surface: pygame.Surface, rect: pygame.Rect, color=PALETTE.panel, border=PALETTE.panel_light) -> None:
    pygame.draw.rect(surface, color, rect, border_radius=8)
    pygame.draw.rect(surface, border, rect, width=1, border_radius=8)


def draw_button(surface: pygame.Surface, rect: pygame.Rect, label: str, font: pygame.font.Font, selected: bool, accent: tuple[int, int, int]) -> None:
    fill = accent if selected else PALETTE.panel_light
    text_color = PALETTE.black if selected else PALETTE.text
    pygame.draw.rect(surface, fill, rect, border_radius=8)
    pygame.draw.rect(surface, PALETTE.white if selected else PALETTE.muted, rect, width=1, border_radius=8)
    draw_centered(surface, font, label, rect.center, text_color)


def draw_background(surface: pygame.Surface, t: float) -> None:
    surface.fill(PALETTE.ink)
    width, height = surface.get_size()
    for i in range(18):
        x = int((i * 83 + t * 18) % (width + 120) - 60)
        y = int(80 + math.sin(t * 0.8 + i) * 22 + i * 35)
        color = (21 + i % 3 * 6, 28 + i % 4 * 4, 42 + i % 5 * 5)
        pygame.draw.line(surface, color, (x, y), (x + 70, y + 12), 2)


def draw_eye(surface: pygame.Surface, center: tuple[int, int], radius: int, accent: tuple[int, int, int], t: float, alert: bool = False) -> None:
    x, y = center
    squeeze = 0.42 if alert else 0.55 + math.sin(t * 4) * 0.05
    eye_rect = pygame.Rect(0, 0, radius * 2, int(radius * 2 * squeeze))
    eye_rect.center = center
    pygame.draw.ellipse(surface, PALETTE.white, eye_rect)
    pygame.draw.ellipse(surface, accent, eye_rect, width=3)
    pupil_radius = max(4, radius // 3)
    pupil_offset = int(math.sin(t * 3) * radius * 0.18)
    pygame.draw.circle(surface, PALETTE.black, (x + pupil_offset, y), pupil_radius)
    pygame.draw.circle(surface, accent, (x + pupil_offset, y), max(2, pupil_radius // 3))


def draw_meter(surface: pygame.Surface, rect: pygame.Rect, fraction: float, accent: tuple[int, int, int]) -> None:
    fraction = max(0.0, min(1.0, fraction))
    pygame.draw.rect(surface, PALETTE.panel_light, rect, border_radius=5)
    fill = rect.copy()
    fill.width = int(rect.width * fraction)
    if fill.width > 0:
        pygame.draw.rect(surface, accent, fill, border_radius=5)
