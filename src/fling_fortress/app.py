"""Pygame app for Fling Fortress."""

from __future__ import annotations

import sys

import pygame

from .physics import (
    BIRD_BY_KEY,
    BirdCharacter,
    Projectile,
    Vec2,
    bird_lineup,
    blast_damage,
    build_level,
    collide_projectile_with_block,
    collide_projectile_with_target,
    dash_projectile,
    split_projectile,
)
from .settings import (
    DIRT,
    FPS,
    GOLD,
    GROUND,
    GROUND_Y,
    HEIGHT,
    ICE,
    SHADOW,
    SKY,
    SKY_DARK,
    SLINGSHOT_POS,
    STEEL,
    STONE,
    TARGET,
    TEXT,
    TITLE,
    WHITE,
    WIDTH,
    WOOD,
)


class FlingFortressApp:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font_title = pygame.font.SysFont("arial", 54, bold=True)
        self.font_big = pygame.font.SysFont("arial", 30, bold=True)
        self.font = pygame.font.SysFont("arial", 21)
        self.font_small = pygame.font.SysFont("arial", 16)
        self.level_number = 1
        self.score = 0
        self.best = 0
        self.level = build_level(self.level_number)
        self.shots_left = self.level.spec.shots
        self.lineup = bird_lineup(self.level_number, self.level.spec.shots)
        self.next_shot_index = 0
        self.state = "aiming"
        self.dragging = False
        self.drag_pos = Vec2(*SLINGSHOT_POS)
        self.projectiles: list[Projectile] = []
        self.message = "Drag from the slingshot and release"

    def run(self) -> int:
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self._handle_event(event)
            self._update(dt)
            self._draw()
        pygame.quit()
        return 0

    def _handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.event.post(pygame.event.Event(pygame.QUIT))
            elif event.key == pygame.K_r:
                self._load_level(self.level_number)
            elif event.key == pygame.K_RETURN and self.state == "level_clear":
                self._next_level()
            elif event.key == pygame.K_SPACE and self.state == "flying":
                self._activate_power()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse = Vec2(*event.pos)
            if self.state == "level_clear":
                self._next_level()
            elif self.state == "game_over":
                self.level_number = 1
                self.score = 0
                self._load_level(1)
            elif self.state == "aiming" and (mouse - Vec2(*SLINGSHOT_POS)).length() < 90:
                self.dragging = True
                self.drag_pos = mouse
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            pull = (Vec2(*SLINGSHOT_POS) - Vec2(*event.pos)).clamp_length(128)
            self.drag_pos = Vec2(*SLINGSHOT_POS) - pull
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
            self.dragging = False
            self._launch()

    def _update(self, dt: float) -> None:
        if self.projectiles and self.state == "flying":
            for projectile in list(self.projectiles):
                projectile.update(dt, self.level.spec.gravity, self.level.spec.wind)
                for block in list(self.level.blocks):
                    if block.alive and collide_projectile_with_block(projectile, block):
                        self.score += 18
                        if projectile.character == "bomb":
                            self._explode(projectile)
                for target in list(self.level.targets):
                    if target.alive and collide_projectile_with_target(projectile, target):
                        self.score += 120
                        if projectile.character == "bomb":
                            self._explode(projectile)
            self.level.blocks = [block for block in self.level.blocks if block.alive]
            self.projectiles = [projectile for projectile in self.projectiles if projectile.active]
            if self.level.cleared:
                self.score += self.level.spec.score_bonus + self.shots_left * 350
                self.best = max(self.best, self.score)
                self.state = "level_clear"
                self.message = "Fortress cleared"
            elif not self.projectiles:
                if self.shots_left <= 0:
                    self.best = max(self.best, self.score)
                    self.state = "game_over"
                    self.message = "Out of birds"
                else:
                    self.state = "aiming"
                    self.message = "Adjust your next shot"

    def _launch(self) -> None:
        if self.shots_left <= 0:
            return
        anchor = Vec2(*SLINGSHOT_POS)
        pull = anchor - self.drag_pos
        if pull.length() < 12:
            self.message = "Pull farther to launch"
            return
        bird = self._current_bird()
        velocity = pull * 5.8
        self.projectiles = [Projectile(anchor, velocity, bird.radius, bird.key, bird.damage_scale)]
        self.shots_left -= 1
        self.next_shot_index += 1
        self.state = "flying"
        self.message = f"{bird.name} away - Space for power"

    def _load_level(self, number: int) -> None:
        self.level_number = number
        self.level = build_level(number)
        self.shots_left = self.level.spec.shots
        self.lineup = bird_lineup(number, self.level.spec.shots)
        self.next_shot_index = 0
        self.state = "aiming"
        self.dragging = False
        self.drag_pos = Vec2(*SLINGSHOT_POS)
        self.projectiles = []
        self.message = f"{self._current_bird().name}: {self._current_bird().description}"

    def _next_level(self) -> None:
        self._load_level(self.level_number + 1)

    def _current_bird(self) -> BirdCharacter:
        index = min(self.next_shot_index, len(self.lineup) - 1)
        return self.lineup[index]

    def _activate_power(self) -> None:
        if not self.projectiles:
            return
        active = self.projectiles[0]
        bird = BIRD_BY_KEY[active.character]
        if bird.power == "split":
            extra = split_projectile(active)
            if extra:
                self.projectiles.extend(extra)
                self.message = "Blue split!"
        elif bird.power == "dash":
            dash_projectile(active)
            self.message = "Dash surge!"
        elif bird.power == "blast":
            self._explode(active)
        elif bird.power == "heavy":
            active.damage_scale = max(active.damage_scale, 1.85)
            active.power_used = True
            self.message = "Tank smash armed"

    def _explode(self, projectile: Projectile) -> None:
        if projectile.power_used:
            return
        projectile.power_used = True
        projectile.active = False
        hits = blast_damage(projectile.pos, self.level.blocks, self.level.targets, radius=118, force=130)
        self.score += hits * 45
        self.message = "Bomb blast!"

    def _draw(self) -> None:
        self._draw_world()
        self._draw_fortress()
        self._draw_slingshot()
        self._draw_projectile()
        self._draw_hud()
        if self.state in {"level_clear", "game_over"}:
            self._draw_overlay()
        pygame.display.flip()

    def _draw_world(self) -> None:
        self.screen.fill(SKY)
        for i in range(6):
            y = 85 + i * 30
            pygame.draw.circle(self.screen, SKY_DARK, (80 + i * 210, y), 46, 2)
        pygame.draw.rect(self.screen, GROUND, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
        pygame.draw.rect(self.screen, DIRT, (0, GROUND_Y + 44, WIDTH, HEIGHT - GROUND_Y - 44))
        for x in range(0, WIDTH, 36):
            pygame.draw.line(self.screen, (73, 126, 65), (x, GROUND_Y), (x + 18, GROUND_Y + 11), 3)

    def _draw_fortress(self) -> None:
        for block in self.level.blocks:
            color = {"stone": STONE, "wood": WOOD, "ice": ICE, "steel": STEEL}[block.material]
            rect = pygame.Rect(int(block.x), int(block.y), int(block.w), int(block.h))
            pygame.draw.rect(self.screen, SHADOW, rect.move(4, 4), border_radius=5)
            pygame.draw.rect(self.screen, color, rect, border_radius=5)
            pygame.draw.rect(self.screen, WHITE, rect, 1, border_radius=5)
        for target in self.level.targets:
            if not target.alive:
                continue
            center = (int(target.pos.x), int(target.pos.y))
            pygame.draw.circle(self.screen, SHADOW, (center[0] + 3, center[1] + 4), int(target.radius))
            pygame.draw.circle(self.screen, TARGET, center, int(target.radius))
            pygame.draw.circle(self.screen, (55, 113, 58), center, int(target.radius), 3)
            pygame.draw.circle(self.screen, WHITE, (center[0] - 6, center[1] - 4), 4)
            pygame.draw.circle(self.screen, WHITE, (center[0] + 6, center[1] - 4), 4)
            pygame.draw.circle(self.screen, TEXT, (center[0] - 6, center[1] - 4), 2)
            pygame.draw.circle(self.screen, TEXT, (center[0] + 6, center[1] - 4), 2)

    def _draw_slingshot(self) -> None:
        anchor = Vec2(*SLINGSHOT_POS)
        pygame.draw.line(self.screen, (88, 57, 38), (anchor.x - 20, anchor.y + 52), (anchor.x - 8, anchor.y - 36), 11)
        pygame.draw.line(self.screen, (88, 57, 38), (anchor.x + 20, anchor.y + 52), (anchor.x + 8, anchor.y - 36), 11)
        pygame.draw.line(self.screen, (70, 42, 28), (anchor.x - 9, anchor.y - 22), (anchor.x + 9, anchor.y - 22), 5)
        bird_pos = self.drag_pos if self.dragging else anchor
        if self.dragging:
            pygame.draw.line(self.screen, (45, 32, 31), (anchor.x - 8, anchor.y - 22), (bird_pos.x, bird_pos.y), 4)
            pygame.draw.line(self.screen, (45, 32, 31), (anchor.x + 8, anchor.y - 22), (bird_pos.x, bird_pos.y), 4)
            self._draw_trajectory(anchor - bird_pos)
        if self.state == "aiming":
            self._draw_bird(bird_pos, self._current_bird())

    def _draw_trajectory(self, pull: Vec2) -> None:
        pos = Vec2(*SLINGSHOT_POS)
        vel = pull * 5.8
        for step in range(1, 18):
            t = step * 0.13
            x = pos.x + vel.x * t + 0.5 * self.level.spec.wind * t * t
            y = pos.y + vel.y * t + 0.5 * self.level.spec.gravity * t * t
            if y > GROUND_Y:
                break
            pygame.draw.circle(self.screen, WHITE, (int(x), int(y)), max(2, 6 - step // 4))

    def _draw_projectile(self) -> None:
        for projectile in self.projectiles:
            self._draw_bird(projectile.pos, BIRD_BY_KEY[projectile.character])

    def _draw_bird(self, pos: Vec2, bird: BirdCharacter) -> None:
        center = (int(pos.x), int(pos.y))
        radius = int(bird.radius)
        pygame.draw.circle(self.screen, SHADOW, (center[0] + 3, center[1] + 5), radius)
        pygame.draw.circle(self.screen, bird.color, center, radius)
        pygame.draw.polygon(self.screen, GOLD, [(center[0] + radius - 4, center[1] - 2), (center[0] + radius + 14, center[1] + 3), (center[0] + radius - 4, center[1] + 8)])
        pygame.draw.circle(self.screen, WHITE, (center[0] + 4, center[1] - 6), 5)
        pygame.draw.circle(self.screen, TEXT, (center[0] + 6, center[1] - 6), 2)
        pygame.draw.line(self.screen, TEXT, (center[0] - 10, center[1] - 10), (center[0] + 2, center[1] - 13), 3)
        if bird.power == "blast":
            pygame.draw.circle(self.screen, (245, 112, 54), (center[0] - 7, center[1] + 5), 4)
        elif bird.power == "split":
            pygame.draw.circle(self.screen, WHITE, (center[0] - 8, center[1] + 7), 3)

    def _draw_hud(self) -> None:
        title = self.font_title.render(TITLE, True, TEXT)
        self.screen.blit(title, (28, 22))
        lines = [
            f"Level {self.level_number}",
            f"Score {self.score}",
            f"Best {self.best}",
            f"Birds {self.shots_left}",
            f"Wind {self.level.spec.wind:+.0f}",
            self.level.spec.structure.title(),
        ]
        x = 32
        for line in lines:
            image = self.font.render(line, True, TEXT)
            self.screen.blit(image, (x, 88))
            x += image.get_width() + 28
        hint = self.font_small.render(f"{self.message}  |  Space power  R restart  Esc quit", True, TEXT)
        self.screen.blit(hint, (32, 120))
        self._draw_lineup()

    def _draw_lineup(self) -> None:
        x = 32
        y = 150
        label = self.font_small.render("Lineup", True, TEXT)
        self.screen.blit(label, (x, y - 23))
        for index, bird in enumerate(self.lineup[self.next_shot_index : self.next_shot_index + 6]):
            center = Vec2(x + index * 44 + 16, y + 16)
            self._draw_bird(center, bird)
            if index == 0 and self.state == "aiming":
                pygame.draw.circle(self.screen, GOLD, (int(center.x), int(center.y)), int(bird.radius + 7), 2)

    def _draw_overlay(self) -> None:
        layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        layer.fill((0, 0, 0, 115))
        self.screen.blit(layer, (0, 0))
        rect = pygame.Rect(WIDTH // 2 - 260, HEIGHT // 2 - 105, 520, 190)
        pygame.draw.rect(self.screen, WHITE, rect, border_radius=10)
        pygame.draw.rect(self.screen, TEXT, rect, 2, border_radius=10)
        title = "Level Clear" if self.state == "level_clear" else "Game Over"
        subtitle = "Enter or click for next level" if self.state == "level_clear" else "Click to restart from level 1"
        image = self.font_title.render(title, True, TEXT)
        self.screen.blit(image, image.get_rect(center=(WIDTH // 2, rect.y + 62)))
        text = self.font_big.render(subtitle, True, TEXT)
        self.screen.blit(text, text.get_rect(center=(WIDTH // 2, rect.y + 124)))


def main(argv: list[str] | None = None) -> int:
    _ = argv if argv is not None else sys.argv[1:]
    return FlingFortressApp().run()
