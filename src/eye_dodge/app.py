"""Main Pygame application."""

from __future__ import annotations

import sys

import pygame

from .input_state import InputState, keyboard_vector
from .models import Vec2
from .registry import create_mode, mode_infos
from .sensors import SensorConfig, SensorController
from .settings import FPS, HEIGHT, PALETTE, TITLE, WIDTH
from .storage import ScoreRecord, ScoreStore
from .ui import Fonts, draw_background, draw_button, draw_centered, draw_panel, draw_text


class EyeDodgeApp:
    def __init__(self, use_sensors: bool = False) -> None:
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.fonts = Fonts.load()
        self.store = ScoreStore()
        self.infos = mode_infos()
        self.selected = 0
        self.state = "menu"
        self.mode = create_mode(self.infos[self.selected].key)
        self.mouse_target = Vec2(WIDTH / 2, HEIGHT / 2)
        self.sensor = SensorController(SensorConfig(WIDTH, HEIGHT, enabled=use_sensors))
        self.sensor.start()
        self.saved_game_over = False
        self._palm_was_open = False

    def run(self) -> int:
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEMOTION:
                    self.mouse_target = Vec2(*event.pos)
            self._handle_events(events)
            self._update(dt)
            self._handle_sensor_confirm()
            self._draw()
        self.sensor.stop()
        pygame.quit()
        return 0

    def _handle_events(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN:
                if self.state == "menu":
                    if event.key in (pygame.K_DOWN, pygame.K_s):
                        self.selected = (self.selected + 1) % len(self.infos)
                    elif event.key in (pygame.K_UP, pygame.K_w):
                        self.selected = (self.selected - 1) % len(self.infos)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self._start_selected()
                    elif event.key == pygame.K_h:
                        self._toggle_sensors()
                    elif event.key == pygame.K_l:
                        self.state = "leaderboard"
                elif self.state == "leaderboard":
                    if event.key in (pygame.K_ESCAPE, pygame.K_l):
                        self.state = "menu"
                elif self.state == "playing":
                    if event.key == pygame.K_p:
                        self.state = "paused"
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "menu"
                elif self.state == "paused":
                    if event.key in (pygame.K_p, pygame.K_RETURN, pygame.K_SPACE):
                        self.state = "playing"
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "menu"
                elif self.state == "game_over":
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self._start_selected()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "menu"
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == "menu":
                    self._click_menu(event.pos)
                elif self.state == "game_over":
                    self._start_selected()

    def _update(self, dt: float) -> None:
        if self.state != "playing":
            return
        snapshot = self.sensor.snapshot()
        keys = pygame.key.get_pressed()
        input_state = InputState(
            target=self.mouse_target,
            move=keyboard_vector(keys),
            dash=keys[pygame.K_SPACE] or snapshot.pinch,
            confirm=keys[pygame.K_RETURN] or snapshot.open_palm,
            pause=keys[pygame.K_p],
            back=keys[pygame.K_ESCAPE],
            sensor=snapshot,
        )
        self.mode.update(dt, input_state)
        if self.mode.score.over:
            self._save_score()
            self.state = "game_over"

    def _draw(self) -> None:
        draw_background(self.screen, pygame.time.get_ticks() / 1000)
        if self.state == "menu":
            self._draw_menu()
        elif self.state == "leaderboard":
            self._draw_leaderboard()
        else:
            self.mode.draw(self.screen, self.fonts)
            self._draw_sensor_badge()
            if self.state == "paused":
                self._draw_overlay("Paused", "Enter resumes   Esc returns to menu")
            elif self.state == "game_over":
                self._draw_overlay("Game Over", "Enter restarts   Esc returns to menu")
        pygame.display.flip()

    def _draw_menu(self) -> None:
        draw_text(self.screen, self.fonts.title, TITLE, (54, 42), PALETTE.text)
        draw_text(self.screen, self.fonts.body, "Five fast subgames. Eyes, hands, fingers, mouse, or keyboard.", (58, 112), PALETTE.muted)
        self._draw_sensor_badge()
        y = 176
        for index, info in enumerate(self.infos):
            rect = pygame.Rect(58, y + index * 88, 520, 68)
            draw_button(self.screen, rect, info.title, self.fonts.heading, index == self.selected, info.accent)
            draw_text(self.screen, self.fonts.small, info.tagline, (600, rect.y + 8), PALETTE.text)
            draw_text(self.screen, self.fonts.small, f"Best {self.store.best_for(info.key)}", (600, rect.y + 36), PALETTE.gold)
        panel = pygame.Rect(58, HEIGHT - 96, WIDTH - 116, 54)
        draw_panel(self.screen, panel)
        draw_text(self.screen, self.fonts.small, "Move: arrows/WASD/mouse  Dash: Space/pinch  Sensors: H  Pause: P", (panel.x + 18, panel.y + 19), PALETTE.muted)
        draw_text(self.screen, self.fonts.small, "Leaderboard: L", (WIDTH - 190, panel.y + 19), PALETTE.gold)

    def _draw_leaderboard(self) -> None:
        draw_text(self.screen, self.fonts.title, "Leaderboard", (54, 42), PALETTE.text)
        draw_text(self.screen, self.fonts.body, "Top local runs across every mode", (58, 112), PALETTE.muted)
        records = self.store.load()[:10]
        panel = pygame.Rect(58, 170, WIDTH - 116, 440)
        draw_panel(self.screen, panel)
        if not records:
            draw_centered(self.screen, self.fonts.heading, "No runs yet", panel.center, PALETTE.muted)
        for index, record in enumerate(records):
            y = panel.y + 28 + index * 38
            draw_text(self.screen, self.fonts.body, f"{index + 1:02d}", (panel.x + 24, y), PALETTE.gold)
            draw_text(self.screen, self.fonts.body, record.mode.replace("_", " ").title(), (panel.x + 80, y), PALETTE.text)
            draw_text(self.screen, self.fonts.body, f"{record.score}", (panel.x + 420, y), PALETTE.cyan)
            draw_text(self.screen, self.fonts.small, f"level {record.level}  combo {record.combo}  {record.seconds}s", (panel.x + 570, y + 4), PALETTE.muted)
        draw_text(self.screen, self.fonts.small, "Esc returns to menu", (58, HEIGHT - 70), PALETTE.muted)

    def _draw_sensor_badge(self) -> None:
        snapshot = self.sensor.snapshot()
        rect = pygame.Rect(WIDTH - 330, 30, 286, 44)
        draw_panel(self.screen, rect, PALETTE.panel)
        color = PALETTE.lime if snapshot.active else PALETTE.gold if snapshot.enabled else PALETTE.muted
        label = f"Sensor: {snapshot.source} - {snapshot.message}"
        draw_text(self.screen, self.fonts.small, label[:42], (rect.x + 14, rect.y + 14), color)

    def _draw_overlay(self, title: str, subtitle: str) -> None:
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 150))
        self.screen.blit(shade, (0, 0))
        rect = pygame.Rect(WIDTH // 2 - 230, HEIGHT // 2 - 92, 460, 170)
        draw_panel(self.screen, rect)
        draw_centered(self.screen, self.fonts.title, title, (WIDTH // 2, rect.y + 56), PALETTE.text)
        draw_centered(self.screen, self.fonts.body, subtitle, (WIDTH // 2, rect.y + 116), PALETTE.muted)

    def _click_menu(self, pos: tuple[int, int]) -> None:
        for index in range(len(self.infos)):
            if pygame.Rect(58, 176 + index * 88, 520, 68).collidepoint(pos):
                self.selected = index
                self._start_selected()
                return

    def _start_selected(self) -> None:
        self.mode = create_mode(self.infos[self.selected].key)
        self.state = "playing"
        self.saved_game_over = False

    def _save_score(self) -> None:
        if self.saved_game_over:
            return
        self.saved_game_over = True
        self.store.add(
            ScoreRecord(
                mode=self.mode.key,
                score=self.mode.score.score,
                level=self.mode.score.level,
                combo=self.mode.score.best_combo,
                seconds=int(self.mode.score.elapsed),
            )
        )

    def _toggle_sensors(self) -> None:
        if self.sensor.config.enabled:
            self.sensor.stop()
            self.sensor = SensorController(SensorConfig(WIDTH, HEIGHT, enabled=False))
        else:
            self.sensor = SensorController(SensorConfig(WIDTH, HEIGHT, enabled=True))
            self.sensor.start()

    def _handle_sensor_confirm(self) -> None:
        snapshot = self.sensor.snapshot()
        if not snapshot.open_palm:
            self._palm_was_open = False
            return
        if self._palm_was_open:
            return
        self._palm_was_open = True
        if self.state == "menu":
            self._start_selected()
        elif self.state == "paused":
            self.state = "playing"
        elif self.state == "game_over":
            self._start_selected()


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    use_sensors = "--sensors" in argv
    app = EyeDodgeApp(use_sensors=use_sensors)
    return app.run()
