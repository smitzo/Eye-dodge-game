# Architecture

Eye Dodge Arcade is organized around small gameplay modules and a single Pygame app shell.

## Runtime Flow

1. `eye_dodge.app.EyeDodgeApp` owns the Pygame window, menu state, and main loop.
2. `eye_dodge.registry` maps menu keys to playable mode classes.
3. Each mode inherits from `modes.base.BaseMode` for movement, scoring, collisions, dash, particles, and HUD.
4. `eye_dodge.sensors.SensorController` runs optional webcam tracking in a background thread.
5. `eye_dodge.storage.ScoreStore` persists local high scores in JSON.

## Design Choices

- Core models are dataclasses so they are simple to test.
- Camera control is optional to keep the base install reliable.
- Modes share the same scoring and level curve but vary spawn patterns.
- Rendering helpers are centralized in `ui.py` to keep modes focused on gameplay.

## Extension Points

- Add a mode class under `src/eye_dodge/modes/`.
- Add its metadata in `difficulty.py`.
- Register it in `registry.py` and `settings.MODES`.
- Add mode-specific tests in `tests/`.
