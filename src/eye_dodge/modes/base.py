"""Shared mode behavior."""

from __future__ import annotations

import math
import random
from abc import ABC, abstractmethod

import pygame

from ..difficulty import Difficulty, difficulty_for
from ..input_state import InputState
from ..models import Collectible, Hazard, Player, ScoreState, Vec2
from ..particles import ParticleBurst
from ..settings import HEIGHT, PALETTE, PLAYER_RADIUS, WIDTH
from ..ui import Fonts, draw_eye, draw_meter, draw_text


class BaseMode(ABC):
    key = "base"
    title = "Base Mode"
    accent = PALETTE.cyan

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.player = Player(Vec2(WIDTH / 2, HEIGHT - 96), PLAYER_RADIUS)
        self.score = ScoreState()
        self.hazards: list[Hazard] = []
        self.collectibles: list[Collectible] = []
        self.time = 0.0
        self.spawn_timer = 0.0
        self.message = "Dodge the watchers"
        self.hit_flash = 0.0
        self.particles = ParticleBurst(self.rng)

    @property
    def difficulty(self) -> Difficulty:
        return difficulty_for(self.score.score)

    def update(self, dt: float, input_state: InputState) -> None:
        self.time += dt
        self.score.elapsed += dt
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.player.tick(dt)
        self._move_player(dt, input_state)
        self._tick_entities(dt)
        self.particles.update(dt)
        self._spawn(dt)
        self._collide()
        self.score.level = self.difficulty.level
        self.score.add_points(max(1, int(8 * self.difficulty.point_multiplier * dt)), "Surviving")

    def draw(self, surface: pygame.Surface, fonts: Fonts) -> None:
        for collectible in self.collectibles:
            pulse = 1 + math.sin(collectible.pulse * 7) * 0.15
            pygame.draw.circle(surface, collectible.color, (int(collectible.pos.x), int(collectible.pos.y)), int(collectible.radius * pulse))
            pygame.draw.circle(surface, PALETTE.white, (int(collectible.pos.x), int(collectible.pos.y)), int(collectible.radius * 0.45), 1)
        for hazard in self.hazards:
            draw_eye(surface, (int(hazard.pos.x), int(hazard.pos.y)), int(hazard.radius), hazard.color, self.time + hazard.pulse, alert=hazard.kind == "laser")
        self.particles.draw(surface)
        color = PALETTE.white if not self.player.protected else self.accent
        pygame.draw.circle(surface, color, (int(self.player.pos.x), int(self.player.pos.y)), int(self.player.radius))
        pygame.draw.circle(surface, self.accent, (int(self.player.pos.x), int(self.player.pos.y)), int(self.player.radius + 7), 2)
        if self.player.dash_flash > 0:
            pygame.draw.circle(surface, self.accent, (int(self.player.pos.x), int(self.player.pos.y)), int(self.player.radius + 20), 2)
        self.draw_hud(surface, fonts)

    def draw_hud(self, surface: pygame.Surface, fonts: Fonts) -> None:
        draw_text(surface, fonts.heading, self.title, (26, 20), self.accent)
        draw_text(surface, fonts.body, f"Score {self.score.score}", (26, 58))
        draw_text(surface, fonts.body, f"Level {self.score.level}", (180, 58), PALETTE.gold)
        draw_text(surface, fonts.body, f"Lives {self.score.lives}", (286, 58), PALETTE.coral if self.score.lives == 1 else PALETTE.text)
        draw_text(surface, fonts.body, f"Combo {self.score.combo}", (392, 58), PALETTE.lime if self.score.combo else PALETTE.muted)
        draw_text(surface, fonts.small, self.message, (26, 92), PALETTE.muted)
        if self.score.events:
            draw_text(surface, fonts.small, "  ".join(self.score.events[-3:]), (26, 112), PALETTE.gold)
        draw_meter(surface, pygame.Rect(WIDTH - 190, 30, 150, 10), 1 - self.player.dash_cooldown / 0.9, self.accent)
        draw_text(surface, fonts.small, "dash", (WIDTH - 190, 44), PALETTE.muted)
        if self.hit_flash > 0:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((247, 106, 111, int(90 * self.hit_flash)))
            surface.blit(overlay, (0, 0))

    def reset(self) -> None:
        self.__init__(self.rng)

    def _move_player(self, dt: float, input_state: InputState) -> None:
        speed = 430
        sensor_point = None
        if input_state.sensor and input_state.sensor.active:
            sensor_point = input_state.sensor.hand or input_state.sensor.gaze
        target = sensor_point or input_state.target
        if sensor_point:
            smoothing = self.difficulty.sensor_smoothing
            self.player.pos.x += (target.x - self.player.pos.x) * (1 - smoothing)
            self.player.pos.y += (target.y - self.player.pos.y) * (1 - smoothing)
        else:
            self.player.pos.x += input_state.move.x * speed * dt
            self.player.pos.y += input_state.move.y * speed * dt
            if input_state.move.x == 0 and input_state.move.y == 0:
                self.player.pos.x += (target.x - self.player.pos.x) * min(1.0, dt * 6)
                self.player.pos.y += (target.y - self.player.pos.y) * min(1.0, dt * 6)
        if input_state.dash and self.player.can_dash:
            self.player.invulnerable_for = 0.28
            self.player.dash_cooldown = 0.9
            self.player.dash_flash = 0.18
            self.score.add_points(25, "Dash")
            self.particles.burst(self.player.pos, self.accent, count=8, speed=120)
        self.player.pos.clamp(self.player.radius, 118, WIDTH - self.player.radius, HEIGHT - self.player.radius)

    def _tick_entities(self, dt: float) -> None:
        for hazard in self.hazards:
            hazard.update(dt)
        for collectible in self.collectibles:
            collectible.update(dt)
        self.hazards = [item for item in self.hazards if -140 < item.pos.x < WIDTH + 140 and -140 < item.pos.y < HEIGHT + 140]
        self.collectibles = [item for item in self.collectibles if -80 < item.pos.x < WIDTH + 80 and -80 < item.pos.y < HEIGHT + 80]

    def _collide(self) -> None:
        for collectible in list(self.collectibles):
            if self.player.pos.distance_to(collectible.pos) <= self.player.radius + collectible.radius:
                self.score.add_combo()
                bonus = collectible.value + self.score.combo * 6
                self.score.add_points(bonus, f"+{bonus}")
                self.particles.burst(collectible.pos, collectible.color, count=16, speed=210)
                self.collectibles.remove(collectible)
        if self.player.protected:
            return
        for hazard in list(self.hazards):
            if self.player.pos.distance_to(hazard.pos) <= self.player.radius + hazard.radius * 0.72:
                self.score.hit()
                self.hit_flash = 0.7
                self.particles.burst(self.player.pos, PALETTE.coral, count=22, speed=260)
                self.player.invulnerable_for = 1.0
                self.message = "Hit! regain rhythm"
                if hazard in self.hazards:
                    self.hazards.remove(hazard)
                break

    @abstractmethod
    def _spawn(self, dt: float) -> None:
        """Spawn hazards and collectibles."""
